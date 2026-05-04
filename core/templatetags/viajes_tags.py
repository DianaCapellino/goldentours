from django import template

register = template.Library()

_SERVICE_ICONS = {
    'AC': 'bi-building',
    'FB': 'bi-cup-hot',
    'GU': 'bi-person-badge',
    'TF': 'bi-car-front',
    'TR': 'bi-bus-front',
    'EN': 'bi-ticket-perforated',
    'EX': 'bi-map',
    'CI': 'bi-car-front-fill',
    'IM': 'bi-receipt',
    'WE': 'bi-hand-wave',
    'FT': 'bi-airplane',
    'IN': 'bi-x-circle',
}


@register.filter
def service_icon(code):
    return _SERVICE_ICONS.get(code, 'bi-circle')


@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)
