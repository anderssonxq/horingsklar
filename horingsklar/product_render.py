"""Standalone product exports. Historical v1/v2 renderers and saved bytes stay intact."""
from datetime import date

MONTHS=('januar','februar','mars','april','mai','juni','juli','august','september','oktober','november','desember')
REASONS={
    'missing_year':'År mangler i teksten',
    'invalid_date':'Datoen i teksten er ugyldig',
    'invalid_time':'Klokkeslettet i teksten er ugyldig',
    'conflicting_date':'Kilden gir motstridende datoer',
    'conflicting_time':'Kilden gir motstridende klokkeslett',
    'different_date_candidates':'Flere forskjellige datoer må avklares',
    'qualified_role':'Datoens betydning er forbeholden eller uklar',
    'unsupported_time_syntax':'Klokkeslettets skrivemåte må kontrolleres',
    'unsupported_time_precision':'Klokkeslettets presisjon må kontrolleres',
    'explicit_timezone_unsupported':'Oppgitt tidssone må kontrolleres',
}


def component_text(part,kind):
    if part['value'] is not None:
        if kind=='date':
            value=date.fromisoformat(part['value'])
            return f'{value.day}. {MONTHS[value.month-1]} {value.year}'
        return part['value']
    reasons=part.get('reasons',[])
    if reasons:return '; '.join(dict.fromkeys(REASONS.get(r,'Opplysningen er uklar og må kontrolleres') for r in reasons))
    label='Dato' if kind=='date' else 'Klokkeslett'
    return label+' ikke oppgitt' if part['state']=='unspecified' else label+' er uklart – må kontrolleres'


def markdown_card(packet,book,result,metadata=None,display_clock=None):
    from .presentation import markdown_card as render
    return render(packet,book,result,metadata,display_clock)
