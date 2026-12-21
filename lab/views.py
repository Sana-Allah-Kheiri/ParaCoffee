import calendar
from datetime import date
from urllib.parse import urlencode

from django.conf import settings
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .engine import CATALOG, DRINKS, ERRORS, RESOURCES, apply_action, initial_state, quote
from .models import Lab
from .prediction import forecast


def number(value, minimum, maximum):
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or len(value) > 19:
        raise ValueError('Not an integer')
    result = int(value)
    if not minimum <= result <= maximum:
        raise ValueError('Out of range')
    return result


def selections(params):
    return ({key: number(params.get(key, '0'), 0, CATALOG['max_cups_per_drink']) for key in DRINKS},
            number(params.get('sugar', '0'), 0, CATALOG['max_sugar_spoons']))


def coin(cents):
    return f'{cents // 100:,}.{cents % 100:02d}'


def station_context(state, cups=None, sugar=0, checked=False, message='', kind=''):
    cups = cups or dict.fromkeys(DRINKS, 0)
    plan = quote(state, cups, sugar)
    action = ('upgrade' if plan['upgrade_cost'] else 'refill' if any(plan['lacks'].values()) else 'brew')
    return dict(catalog=CATALOG, state=state, wallet=coin(state['wallet']), sugar=sugar,
                drinks=[dict(key=k, **v, quantity=cups[k]) for k, v in DRINKS.items()],
                resources=[dict(key=k, **v, stock=state['stock'][k], capacity=state['capacity'][k],
                                need=plan['required'][k], lacks=plan['lacks'][k], steps=plan['steps'][k],
                                percent=round(100 * state['stock'][k] / state['capacity'][k]))
                           for k, v in RESOURCES.items()],
                plan=plan, checked=checked and plan['total'] > 0, action=action,
                refill=coin(plan['refill_cost']), upgrade=coin(plan['upgrade_cost']),
                affordable=state['wallet'] >= plan['refill_cost'] + plan['upgrade_cost'],
                events=[dict(text=entry['text'], cost=coin(entry['cost']) if entry['cost'] else '') for entry in state['log']],
                message=message, kind=kind)


def parse_forecast_date(params):
    fields = ('forecast_year', 'forecast_month', 'forecast_day')

    # A normal first visit has no submitted forecast date.
    if not any(field in params for field in fields):
        return None

    year_text = params.get('forecast_year', '')
    month_text = params.get('forecast_month', '')
    day_text = params.get('forecast_day', '')

    if not (len(year_text) == 4 and year_text.isascii()
            and year_text.isdecimal()):
        raise ValueError('Enter a four-digit year using digits.')

    if not (month_text.isascii() and month_text.isdecimal()):
        raise ValueError('Choose a month from 1 to 12.')

    if not (day_text.isascii() and day_text.isdecimal()
            and 1 <= len(day_text) <= 2):
        raise ValueError('Enter a day using one or two digits.')

    year = int(year_text)
    month = int(month_text)
    day = int(day_text)

    if year < 2027:
        raise ValueError('Choose a forecast year of 2027 or later.')
    if not 1 <= month <= 12:
        raise ValueError('Choose a month from 1 to 12.')
    if not 1 <= day <= calendar.monthrange(year, month)[1]:
        raise ValueError('Choose a valid day for that month and year.')

    return date(year, month, day)




def forecast_context(params):
    try:
        day = parse_forecast_date(params)
        sugar = number(
            params.get('forecast_sugar', '1'),
            0,
            CATALOG['max_sugar_spoons'],
        )
    except ValueError as exc:
        report = dict(
            forecast(),
            error=str(exc),
            required=None,
            drinks=[],
        )
    else:
        report = forecast(day, sugar)

    # prediction.forecast() returns 'day' as an ISO string.
    selected_month = date.fromisoformat(report['day']).month
    report['months'] = [
        {
            'value': str(month),
            'label': calendar.month_name[month],
            'selected': month == selected_month,
        }
        for month in range(1, 13)
    ]
    return report



def page_context(state=None, *, static=False, art=None, forecast_data=None, **kwargs):
    station = station_context(state if state is not None else initial_state(), **kwargs)
    return dict(station, static=static, art=settings.SHOW_CHARACTER_ART if art is None else art,
                forecast=forecast_data if forecast_data is not None else forecast(),
                year=date.today().year,
                home_url='./' if static else reverse('home'), order_url='./' if static else reverse('order'))


def get_lab(request):
    saved = request.session.get('lab')
    lab = Lab.objects.filter(pk=saved).first() if saved else None
    if lab is None:
        lab = Lab.objects.create()
        request.session['lab'] = str(lab.pk)
    return lab


@never_cache
@require_GET
def index(request):
    report = forecast_context(request.GET)
    state = get_lab(request).state
    partial = request.headers.get('HX-Request') == 'true' and request.headers.get('HX-Target') == 'forecast'
    kwargs = {}
    if not partial:
        notice = request.session.pop('notice', '')
        kwargs = dict(message=notice, kind='success' if notice else '')
        if request.GET.get('review') == '1':
            try:
                cups, sugar = selections(request.GET)
                kwargs.update(cups=cups, sugar=sugar, checked=True)
            except ValueError:
                pass
    context = page_context(state, forecast_data=report, **kwargs)
    response = render(request, 'lab/forecast.html' if partial else 'lab/index.html', context)
    patch_vary_headers(response, ('HX-Request', 'HX-Target'))
    return response


@never_cache
@require_POST
def order(request):
    lab = get_lab(request)
    state = lab.state
    action = request.POST.get('action', 'check')
    changed = False
    cups = None
    sugar = 0
    checked = False
    message = kind = ''
    try:
        if action != 'reset':
            cups, sugar = selections(request.POST)
            checked = any(cups.values())
        if action == 'check':
            error = None if checked else 'empty'
        else:
            revision = number(request.POST.get('revision'), 0, 2**63 - 2)
            if action == 'reset' and request.POST.get('confirm') != 'yes':
                new, error = None, 'confirm'
            else:
                new, error = apply_action(state, action, cups, sugar, revision)
            if new is not None:
                changed = bool(Lab.objects.filter(pk=lab.pk, revision=revision)
                               .update(revision=new['revision'], state=new, updated=timezone.now()))
                if changed:
                    state = new
                    kind = 'success'
                    message = new['log'][0]['text'] if new['log'] else 'Station reset. Your stock and 1,000 CrystalCoin are restored.'
                    if action != 'upgrade':
                        cups, sugar, checked = None, 0, False
                else:
                    lab.refresh_from_db()
                    state, error = lab.state, 'stale'
        if error:
            message = ERRORS.get(error, 'Tick the confirmation box before resetting the station.')
            kind = 'error'
    except ValueError:
        message, kind = ERRORS['invalid'], 'error'
    if request.headers.get('HX-Request') != 'true' and changed:
        request.session['notice'] = message
        if action == 'upgrade':
            return redirect(reverse('home') + '?' + urlencode(dict(cups, sugar=sugar, review=1)) + '#quote')
        return redirect(reverse('home') + '#station')
    ctx = page_context(state, cups=cups, sugar=sugar, checked=checked, message=message, kind=kind)
    partial = request.headers.get('HX-Request') == 'true'
    response = render(request, 'lab/station.html' if partial else 'lab/index.html', ctx)
    patch_vary_headers(response, ('HX-Request',))
    return response
