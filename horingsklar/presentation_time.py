"""Current display clocks and conservative calendar eligibility; never inference."""
from datetime import datetime,date,time,timezone
from zoneinfo import ZoneInfo
from .common import Failure

OSLO=ZoneInfo('Europe/Oslo')
ROLES={'meeting':'Møte','site_visit':'Befaring','webinar':'Webinar'}

def display_clock(value=None):
    value=value or datetime.now(timezone.utc)
    if value.tzinfo is None:raise Failure('display_clock_requires_timezone')
    return value.astimezone(OSLO)

def calendar_start(group):
    day=group['date'];clock=group['time']
    if day['state']!='known' or not day['value'] or day.get('reasons'):return None
    try:d=date.fromisoformat(day['value'])
    except ValueError:return None
    if clock['state']=='unspecified' and clock['value'] is None and not clock.get('reasons'):return d
    if clock['state']!='known' or not clock['value'] or clock.get('reasons'):return None
    try:naive=datetime.combine(d,time.fromisoformat(clock['value']))
    except ValueError:return None
    instants=set()
    for fold in (0,1):
        local=naive.replace(tzinfo=OSLO,fold=fold);utc=local.astimezone(timezone.utc)
        if utc.astimezone(OSLO).replace(tzinfo=None)==naive:instants.add(utc)
    return next(iter(instants)) if len(instants)==1 else None

def relative(group,now,deadline=False):
    if group['date']['state']!='known' or not group['date']['value']:return ''
    day=date.fromisoformat(group['date']['value']);days=(day-now.date()).days
    start=calendar_start(group)
    passed=days<0 or isinstance(start,datetime) and start<now
    if passed:return 'Fristen er passert' if deadline else 'Hendelsen er passert'
    if days==0:return 'I dag'
    return f'{days} dager igjen' if deadline else f'{ROLES.get(group.get("role"),"Hendelse")} om {days} dager'

def next_event(result,now):
    eligible=[]
    for index,event in enumerate(result['events']):
        if event.get('role') not in ROLES:continue
        start=calendar_start(event)
        if isinstance(start,datetime):
            if start<now:continue
            key=start
        elif isinstance(start,date):
            if start<now.date():continue
            key=datetime.combine(start,time.min,OSLO)
        else:continue
        eligible.append((key,index))
    return min(eligible)[1] if eligible else None
