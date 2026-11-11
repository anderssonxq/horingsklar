"""python -m horingsklar run|verify"""
import argparse
import json
import sys
from pathlib import Path

from .common import Failure, StopControl
from .pipeline import run
from .verify import verify


def main(argv=None):
    parser = argparse.ArgumentParser(description="Høringsklar: offline norske kontrollutkast")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("run")
    create.add_argument("packet", type=Path)
    create.add_argument("--clock", required=True, help="ISO 8601 reference datetime with offset")
    create.add_argument("--out", type=Path, default=Path("runs"))
    create.add_argument("--stop-file", type=Path)
    second = commands.add_parser('run-v2')
    second.add_argument('packet',type=Path)
    second.add_argument('--clock',required=True)
    second.add_argument('--out',type=Path,default=Path('runs'))
    second.add_argument('--proposal',type=Path)
    second.add_argument('--stop-file',type=Path)
    check = commands.add_parser("verify")
    check.add_argument("directory", type=Path)
    check.add_argument("--stop-file", type=Path)
    prep = commands.add_parser('qwen-prepare', help='Non-generating pinned Task001 setup audit')
    prep.add_argument('--out',type=Path,required=True)
    prep.add_argument('--stop-file',type=Path)
    replay = commands.add_parser('qwen-mock-replay', help='Replay explicit mock envelope; zero inference')
    replay.add_argument('directory',type=Path)
    replay.add_argument('--stop-file',type=Path)
    live = commands.add_parser('qwen-live', help='Pinned local runtime; no completion unless --generate')
    live.add_argument('--out',type=Path,required=True)
    live.add_argument('--generate',action='store_true')
    live.add_argument('--stop-file',type=Path)
    live_replay = commands.add_parser('qwen-live-replay',help='Verify accepted real evidence; no inference')
    live_replay.add_argument('directory',type=Path)
    live_replay.add_argument('--stop-file',type=Path)
    audit = commands.add_parser('qwen-response-audit',help='OFFLINE Task002 reassessment of unchanged saved evidence')
    audit.add_argument('directory',type=Path)
    audit.add_argument('--out',type=Path,required=True)
    audit.add_argument('--stop-file',type=Path)
    templates = commands.add_parser("annotation-template", help="Blank independent R1/R2 records")
    templates.add_argument("packet", type=Path)
    templates.add_argument("--clock", required=True)
    templates.add_argument("--out", type=Path, required=True)
    templates.add_argument("--kind", choices=("HUMAN", "ARTIFICIAL_DEVELOPMENT"), default="HUMAN")
    disagreement = commands.add_parser("annotation-check", help="Validate completed records; never infer agreement")
    disagreement.add_argument("r1", type=Path)
    disagreement.add_argument("r2", type=Path)
    disagreement.add_argument("--out", type=Path, required=True)
    agreed = commands.add_parser("annotation-agree", help="Accept only supplied completed adjudication")
    agreed.add_argument("r1", type=Path)
    agreed.add_argument("r2", type=Path)
    agreed.add_argument("adjudication", type=Path)
    agreed.add_argument("--out", type=Path, required=True)
    score = commands.add_parser("annotation-compare", help="Compare saved prediction; no extraction")
    score.add_argument("prediction", type=Path)
    score.add_argument("agreement", type=Path)
    score.add_argument("--out", type=Path, required=True)
    for command in (templates, disagreement, agreed, score):
        command.add_argument("--stop-file", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command=='qwen-response-audit':
            from .offline_reassessment import reassess
            report=reassess(args.directory,args.out,StopControl(args.stop_file))
            print(json.dumps({'directory':str(args.out),'original_verdict':report['original']['execution_verdict'],
                'runtime_contract':report['runtime_contract']['status'],'proposal_verdict':report['proposal'].get('code'),
                'new_model_calls':0,'budget_remaining':0}))
            return 0
        if args.command=='qwen-live':
            from .qwen_live import execute
            directory,report=execute(args.out.resolve(),args.generate,stop=StopControl(args.stop_file))
            print(json.dumps({'directory':str(directory),'status':report['status'],'code':report['failure_code'],
                'requests_reserved':report['new_requests_reserved'],'requests_sent':report['new_requests_sent'],
                'requests_completed':report['new_requests_completed']}))
            return 0 if report['status'] in ('proposal_accepted','runtime_ready_no_request') else 2
        if args.command=='qwen-live-replay':
            from .qwen_live import replay_real
            print(json.dumps(replay_real(args.directory,StopControl(args.stop_file))))
            return 0
        if args.command=='qwen-prepare':
            from .model_dev import prepare
            report=prepare(args.out,stop=StopControl(args.stop_file))
            print(json.dumps({'directory':str(args.out),'status':report['status'],'code':report['failure_code'],'model_calls':0}))
            return 2
        if args.command=='qwen-mock-replay':
            from .model_dev import verify_mock
            print(json.dumps(verify_mock(args.directory,StopControl(args.stop_file))))
            return 0
        if args.command=='run-v2':
            from .v2_io import run as run_v2
            directory,status,code=run_v2(args.packet,args.out,args.clock,args.proposal,StopControl(args.stop_file))
            print(json.dumps({'directory':str(directory),'status':status,'failure_code':code}))
            return 2 if code else 0
        if args.command.startswith("annotation-"):
            from .annotations import agree, disagreements, generate_templates
            from .scoring import compare_prediction
            stop = StopControl(args.stop_file)
            if args.command == "annotation-template":
                report = generate_templates(args.packet, args.clock, args.out, args.kind, stop)
            elif args.command == "annotation-check":
                report = disagreements(args.r1, args.r2, args.out, stop)
            elif args.command == "annotation-agree":
                report = agree(args.r1, args.r2, args.adjudication, args.out, stop)
            else:
                report = compare_prediction(args.prediction, args.agreement, args.out, stop)
            # Free text in records stays in saved artifacts, not terminal errors/logs.
            print(json.dumps({"directory": str(args.out), "status": report.get("status", report.get("completion", "comparison_written"))}))
            return 0
        if args.command == "run":
            directory, status, code = run(args.packet, args.out, args.clock, StopControl(args.stop_file))
            print(json.dumps({"directory": str(directory), "status": status, "failure_code": code}, ensure_ascii=True))
            return 2 if status == "rejected" else 0
        print(json.dumps(verify(args.directory, StopControl(args.stop_file)), ensure_ascii=True))
        return 0
    except Failure as exc:
        print(json.dumps({"verified": False, "code": str(exc)}))
        return 1
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print(json.dumps({"verified": False, "code": "artifact_or_output_error"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
