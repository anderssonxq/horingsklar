"""Historical capped journal and explicit append-only successor product policy."""
from datetime import datetime,timezone
import os
from pathlib import Path
import uuid
from .common import PROJECT_ROOT,Failure,canonical,read_json
from .admission import require


class DevelopmentAllowance:
    LIMIT=20
    def __init__(self,root=PROJECT_ROOT):self.directory=root/'task-state/prototype-development'

    def reserve(self,run_id):
        self.directory.mkdir(parents=True,exist_ok=True)
        header=self.directory/'allowance.json'
        specification={'schema_version':1,'allowance_id':'github-issue-2-prototype-development',
                       'limit':self.LIMIT,'historical_task001_untouched':True}
        try:
            with header.open('xb') as f:f.write(canonical(specification));f.flush();os.fsync(f.fileno())
        except FileExistsError:
            require(read_json(header)==specification,'development_budget_state_invalid')
        for number in range(1,self.LIMIT+1):
            path=self.directory/(f'request-{number:02}.json')
            record={'schema_version':1,'allowance_id':specification['allowance_id'],'number':number,
                'run_id':run_id,'state':'send_intent_budget_consumed','owner':uuid.uuid4().hex,
                'recorded_at':datetime.now(timezone.utc).isoformat()}
            try:
                with path.open('xb') as f:f.write(canonical(record));f.flush();os.fsync(f.fileno())
                return record
            except FileExistsError:continue
        raise Failure('prototype_development_allowance_exhausted')

    def used(self):
        return sum((self.directory/f'request-{i:02}.json').exists() for i in range(1,self.LIMIT+1))


class CurrentDevelopmentJournal:
    """Append-only successor policy; never rewrites the historical allowance."""
    def __init__(self,root=PROJECT_ROOT):
        self.legacy=DevelopmentAllowance(root);self.directory=self.legacy.directory/'policy-v2'
        self.policy=read_json(PROJECT_ROOT/'config/product-development-policy.json')
        require(self.policy['lifetime_request_limit'] is None and self.policy['max_requests_per_analysis']==2
                and self.policy['automatic_retries'] is False,'development_policy_invalid')

    @staticmethod
    def append(path,value):
        with path.open('xb') as f:f.write(canonical(value));f.flush();os.fsync(f.fileno())

    def intent(self,run_id,stage):
        require(stage in ('facts','summary','pdf_answer'),'development_policy_invalid')
        self.directory.mkdir(parents=True,exist_ok=True)
        activation=self.directory/'policy.json'
        try:self.append(activation,self.policy)
        except FileExistsError:require(read_json(activation)==self.policy,'development_policy_changed')
        number=21
        while True:
            record={'policy_id':self.policy['policy_id'],'number':number,'run_id':run_id,'stage':stage,
                    'state':'send_intent','origin':'autonomous_development','recorded_at':datetime.now(timezone.utc).isoformat()}
            if stage=='pdf_answer':record.update(request_contract='pdf-answer-1',max_completions_per_question=1)
            try:self.append(self.directory/f'request-{number:06d}.intent.json',record);return record
            except FileExistsError:number+=1

    def event(self,intent,state,code=None):
        require(state in ('completed','accepted','failed','unknown'),'development_policy_invalid')
        self.append(self.directory/f"request-{intent['number']:06d}.{state}.json",
            {**intent,'state':state,'code':code,'recorded_at':datetime.now(timezone.utc).isoformat()})

    def used(self):return self.legacy.used()+len(list(self.directory.glob('request-*.intent.json')))
