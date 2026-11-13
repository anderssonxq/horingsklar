"""ONE durable issue#2 autonomous development allowance; never a user usage cap."""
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
