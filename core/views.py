import datetime
import json
from functools import wraps
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q, Prefetch
from django.http import Http404, JsonResponse
from django.views.decorators.http import require_POST
from django_countries import countries as ALL_COUNTRIES
from .models import (
    Trip, Destination, Supplier, Product, User, UserPermission, Department,
    ClientCategory, Client, ClientFieldDefinition, ClientFieldValue,
    SupplierFieldDefinition, SupplierFieldValue,
    ProductFieldDefinition, ProductFieldValue,
    RateGroup, RateItem, RatePeriod, RateLine,
    SECTIONS, PASTEL_COLORS, THEMES, HOTEL_QUALITY_OPTIONS, RANKING_OPTIONS,
    ATTRACTIONS, INTERESTS, ACCOMMODATION_TYPES, PRODUCT_TYPES, TOUR_TIMING,
    TRANSFER_MODES, SERVICE_MODES, ROOM_TYPES, PAX_BASES, RATE_STATUS, PRICING_TYPE,
)


# ---------------------------------------------------------------------------
# Permission helpers
# ---------------------------------------------------------------------------

def _require_manage_users(view):
    @wraps(view)
    def wrapper(request, agency_slug, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('core:login', agency_slug=agency_slug)
        if not (request.user.is_superuser or request.user.is_agency_admin or request.user.can_manage_users):
            raise Http404
        return view(request, agency_slug, *args, **kwargs)
    return wrapper


def _require_settings_edit(view):
    @wraps(view)
    def wrapper(request, agency_slug, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('core:login', agency_slug=agency_slug)
        if not request.user.has_section_permission('settings', require_edit=True):
            raise Http404
        return view(request, agency_slug, *args, **kwargs)
    return wrapper


def _require_finance_view(view):
    @wraps(view)
    def wrapper(request, agency_slug, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('core:login', agency_slug=agency_slug)
        if not request.user.has_section_permission('finance'):
            raise Http404
        return view(request, agency_slug, *args, **kwargs)
    return wrapper


def _require_finance_edit(view):
    @wraps(view)
    def wrapper(request, agency_slug, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('core:login', agency_slug=agency_slug)
        if not request.user.has_section_permission('finance', require_edit=True):
            raise Http404
        return view(request, agency_slug, *args, **kwargs)
    return wrapper


def _require_products_view(view):
    @wraps(view)
    def wrapper(request, agency_slug, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('core:login', agency_slug=agency_slug)
        if not request.user.has_section_permission('products'):
            raise Http404
        return view(request, agency_slug, *args, **kwargs)
    return wrapper


def _require_products_edit(view):
    @wraps(view)
    def wrapper(request, agency_slug, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('core:login', agency_slug=agency_slug)
        if not request.user.has_section_permission('products', require_edit=True):
            raise Http404
        return view(request, agency_slug, *args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Platform home
# ---------------------------------------------------------------------------

def platform_home(request):
    return render(request, 'platform_home.html')


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def agency_login(request, agency_slug):
    if request.user.is_authenticated:
        return redirect('core:agency_dashboard', agency_slug=agency_slug)
    error = None
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user is not None:
            login(request, user)
            return redirect('core:agency_dashboard', agency_slug=agency_slug)
        error = 'Usuario o contraseña incorrectos.'
    return render(request, 'core/login.html', {'error': error})


@require_POST
def agency_logout(request, agency_slug):
    logout(request)
    return redirect('core:login', agency_slug=agency_slug)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def agency_dashboard(request, agency_slug):
    if not request.user.is_authenticated:
        return redirect('core:login', agency_slug=agency_slug)
    belongs = request.user.is_superuser or request.user.agency == request.agency
    if not belongs:
        raise Http404

    trips = Trip.objects.filter(agency=request.agency)
    confirmed = trips.filter(status='published')

    dest_qs = (
        Destination.objects
        .filter(agency=request.agency)
        .annotate(count=Count('trips', filter=Q(trips__status='published', trips__agency=request.agency)))
        .filter(count__gt=0)
        .order_by('-count')[:5]
    )
    max_count = dest_qs[0].count if dest_qs else 1
    dest_stats = [
        {'name': d.name, 'count': d.count, 'pct': int(d.count / max_count * 100)}
        for d in dest_qs
    ]

    bookings_value = confirmed.aggregate(total=Sum('final_price'))['total']

    context = {
        'kpi_leads': 0,
        'kpi_quotes': 0,
        'trips_confirmed': confirmed.count(),
        'trips_draft': trips.filter(status='draft').count(),
        'trips_total': trips.count(),
        'bookings_value': bookings_value,
        'destinations_count': Destination.objects.filter(agency=request.agency).count(),
        'recent_trips': trips.prefetch_related('destinations').order_by('-updated_at')[:5],
        'dest_stats': dest_stats,
        'today': datetime.date.today().strftime('%A, %d %B %Y').lstrip('0'),
    }
    return render(request, 'core/home.html', context)


# ---------------------------------------------------------------------------
# Public trip views
# ---------------------------------------------------------------------------

def trip_list(request, agency_slug):
    trips = Trip.objects.filter(
        agency=request.agency, status='published'
    ).prefetch_related('destinations')
    return render(request, 'core/trip_list.html', {'trips': trips})


def trip_detail(request, agency_slug, pk):
    trip = get_object_or_404(
        Trip.objects.prefetch_related(
            'days__items__rate_period',
            'days__destination',
            'destinations',
        ),
        pk=pk,
        agency=request.agency,
        status='published',
    )
    return render(request, 'core/trip_detail.html', {'trip': trip})


# ---------------------------------------------------------------------------
# User management
# ---------------------------------------------------------------------------

@_require_manage_users
def user_list(request, agency_slug):
    users = (
        User.objects
        .filter(agency=request.agency)
        .prefetch_related('section_permissions', 'departments')
        .order_by('first_name', 'last_name', 'username')
    )
    return render(request, 'core/users.html', {
        'users': users,
        'sections': SECTIONS,
    })


@_require_manage_users
def user_create(request, agency_slug):
    if request.method == 'POST':
        error = _save_user(request, user=None)
        if error:
            return render(request, 'core/user_form.html', _user_form_context(request, error=error))
        return redirect('core:user_list', agency_slug=agency_slug)
    return render(request, 'core/user_form.html', _user_form_context(request))


@_require_manage_users
def user_edit(request, agency_slug, user_id):
    target = get_object_or_404(User, pk=user_id, agency=request.agency)
    if request.method == 'POST':
        error = _save_user(request, user=target)
        if error:
            return render(request, 'core/user_form.html', _user_form_context(request, target, error=error))
        return redirect('core:user_list', agency_slug=agency_slug)
    return render(request, 'core/user_form.html', _user_form_context(request, target))


@_require_manage_users
@require_POST
def user_delete(request, agency_slug, user_id):
    target = get_object_or_404(User, pk=user_id, agency=request.agency)
    if target.pk != request.user.pk:
        target.delete()
    return redirect('core:user_list', agency_slug=agency_slug)


def _user_form_context(request, user=None, error=None):
    departments = Department.objects.filter(agency=request.agency)
    existing_perms = {}
    if user:
        existing_perms = {p.section: p for p in user.section_permissions.all()}
    return {
        'target_user': user,
        'departments': departments,
        'sections': SECTIONS,
        'existing_perms': existing_perms,
        'pastel_colors': PASTEL_COLORS,
        'error': error,
    }


def _save_user(request, user=None):
    p = request.POST
    username = p.get('username', '').strip()
    first_name = p.get('first_name', '').strip()
    last_name = p.get('last_name', '').strip()
    email = p.get('email', '').strip()
    password = p.get('password', '').strip()
    department_ids = p.getlist('department')
    color = p.get('color', PASTEL_COLORS[0])
    is_activated = bool(p.get('is_activated'))
    can_manage_users = bool(p.get('can_manage_users'))

    if not username:
        return 'El nombre de usuario es obligatorio.'

    is_create = user is None

    if is_create:
        if not password:
            return 'La contraseña es obligatoria al crear un usuario.'
        if User.objects.filter(username=username).exists():
            return f'El usuario "{username}" ya existe.'
        # Auto-assign next pastel if default color selected
        if color == PASTEL_COLORS[0]:
            count = User.objects.filter(agency_id=request.agency.id).count()
            color = PASTEL_COLORS[count % len(PASTEL_COLORS)]
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            agency=request.agency,
        )
    else:
        if username != user.username and User.objects.filter(username=username).exclude(pk=user.pk).exists():
            return f'El usuario "{username}" ya existe.'
        user.username = username
        if password:
            user.set_password(password)

    user.first_name = first_name
    user.last_name = last_name
    user.email = email
    user.color = color
    user.is_activated = is_activated
    user.can_manage_users = can_manage_users
    user.save()
    user.departments.set(department_ids)

    # Sync permissions
    for section, _ in SECTIONS:
        level = p.get(f'perm_{section}', 'none')
        UserPermission.objects.update_or_create(
            user=user, section=section,
            defaults={
                'can_view': level in ('view', 'edit'),
                'can_edit': level == 'edit',
            },
        )

    return None


# ---------------------------------------------------------------------------
# Preferences
# ---------------------------------------------------------------------------

def _prefs_context(request, **extra):
    ctx = {
        'departments': Department.objects.filter(agency=request.agency),
        'categories': ClientCategory.objects.filter(agency=request.agency),
        'client_field_defs': ClientFieldDefinition.objects.filter(agency=request.agency),
        'supplier_field_defs': SupplierFieldDefinition.objects.filter(agency=request.agency),
        'product_field_defs': ProductFieldDefinition.objects.filter(agency=request.agency),
        'product_types_choices': PRODUCT_TYPES,
    }
    ctx.update(extra)
    return ctx


@_require_settings_edit
def preferences(request, agency_slug):
    return render(request, 'core/preferences.html', _prefs_context(request))


@_require_settings_edit
@require_POST
def department_create(request, agency_slug):
    name = request.POST.get('name', '').strip()
    if name:
        Department.objects.get_or_create(agency=request.agency, name=name)
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
def department_edit(request, agency_slug, dept_id):
    dept = get_object_or_404(Department, pk=dept_id, agency=request.agency)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            dept.name = name
            dept.save()
        return redirect('core:preferences', agency_slug=agency_slug)
    return render(request, 'core/preferences.html', _prefs_context(request, edit_dept=dept))


@_require_settings_edit
@require_POST
def department_delete(request, agency_slug, dept_id):
    get_object_or_404(Department, pk=dept_id, agency=request.agency).delete()
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
@require_POST
def category_create(request, agency_slug):
    name = request.POST.get('name', '').strip()
    code = request.POST.get('code', '').strip().upper()
    if name and code:
        ClientCategory.objects.get_or_create(agency=request.agency, code=code, defaults={'name': name})
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
def category_edit(request, agency_slug, cat_id):
    cat = get_object_or_404(ClientCategory, pk=cat_id, agency=request.agency)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        code = request.POST.get('code', '').strip().upper()
        if name and code:
            cat.name = name
            cat.code = code
            cat.save()
        return redirect('core:preferences', agency_slug=agency_slug)
    return render(request, 'core/preferences.html', _prefs_context(request, edit_cat=cat))


@_require_settings_edit
@require_POST
def category_delete(request, agency_slug, cat_id):
    get_object_or_404(ClientCategory, pk=cat_id, agency=request.agency).delete()
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
@require_POST
def client_field_create(request, agency_slug):
    name = request.POST.get('name', '').strip()
    if name:
        ClientFieldDefinition.objects.create(
            agency=request.agency,
            name=name,
            field_type=request.POST.get('field_type', 'text'),
            options=request.POST.get('options', '').strip(),
            required=bool(request.POST.get('required')),
            order=int(request.POST.get('order') or 0),
        )
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
def client_field_edit(request, agency_slug, field_id):
    field_def = get_object_or_404(ClientFieldDefinition, pk=field_id, agency=request.agency)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            field_def.name = name
            field_def.field_type = request.POST.get('field_type', field_def.field_type)
            field_def.options = request.POST.get('options', '').strip()
            field_def.required = bool(request.POST.get('required'))
            field_def.order = int(request.POST.get('order') or 0)
            field_def.save()
        return redirect('core:preferences', agency_slug=agency_slug)
    return render(request, 'core/preferences.html', _prefs_context(request, edit_field=field_def))


@_require_settings_edit
@require_POST
def client_field_delete(request, agency_slug, field_id):
    get_object_or_404(ClientFieldDefinition, pk=field_id, agency=request.agency).delete()
    return redirect('core:preferences', agency_slug=agency_slug)


# ---------------------------------------------------------------------------
# Agency profile
# ---------------------------------------------------------------------------

@_require_settings_edit
def agency_profile(request, agency_slug):
    agency = request.agency
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            agency.name = name
        agency.theme = request.POST.get('theme', agency.theme)
        for field in ('color_primary', 'color_secondary', 'color_accent', 'color_dark', 'color_card_bg'):
            val = request.POST.get(field, '').strip()
            if val:
                setattr(agency, field, val)
        if 'logo' in request.FILES:
            agency.logo = request.FILES['logo']
        agency.save()
        return redirect('core:agency_profile', agency_slug=agency.slug)
    return render(request, 'core/agency_profile.html', {'themes': THEMES})


# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------

@_require_finance_view
def client_list(request, agency_slug):
    clients = (
        Client.objects
        .filter(agency=request.agency)
        .prefetch_related('departments', 'category')
        .order_by('name')
    )
    return render(request, 'core/clients.html', {'clients': clients})


@_require_finance_edit
def client_create(request, agency_slug):
    if request.method == 'POST':
        error = _save_client(request)
        if error:
            return render(request, 'core/client_form.html', _client_form_context(request, error=error))
        return redirect('core:client_list', agency_slug=agency_slug)
    return render(request, 'core/client_form.html', _client_form_context(request))


@_require_finance_edit
def client_edit(request, agency_slug, client_id):
    client = get_object_or_404(Client, pk=client_id, agency=request.agency)
    if request.method == 'POST':
        error = _save_client(request, client=client)
        if error:
            return render(request, 'core/client_form.html', _client_form_context(request, client, error=error))
        return redirect('core:client_list', agency_slug=agency_slug)
    return render(request, 'core/client_form.html', _client_form_context(request, client))


@_require_finance_edit
@require_POST
def client_delete(request, agency_slug, client_id):
    get_object_or_404(Client, pk=client_id, agency=request.agency).delete()
    return redirect('core:client_list', agency_slug=agency_slug)


def _client_form_context(request, client=None, error=None):
    field_defs = ClientFieldDefinition.objects.filter(agency=request.agency)
    custom_values = {}
    if client:
        for cv in client.custom_values.select_related('field'):
            if cv.field.field_type == 'multiselect':
                custom_values[cv.field_id] = [v.strip() for v in cv.value.split(',') if v.strip()]
            else:
                custom_values[cv.field_id] = cv.value
    return {
        'target_client': client,
        'departments': Department.objects.filter(agency=request.agency),
        'categories': ClientCategory.objects.filter(agency=request.agency),
        'countries': ALL_COUNTRIES,
        'field_defs': field_defs,
        'custom_values': custom_values,
        'error': error,
    }


def _save_client(request, client=None):
    p = request.POST
    name = p.get('name', '').strip()
    if not name:
        return 'El nombre del cliente es obligatorio.'
    if client is None:
        client = Client(agency=request.agency)
    client.name = name
    client.website = p.get('website', '').strip()
    client.address = p.get('address', '').strip()
    client.phone_main = p.get('phone_main', '').strip()
    client.phone_emergency = p.get('phone_emergency', '').strip()
    client.country = p.get('country', '').strip()
    client.category_id = p.get('category') or None
    client.is_activated = bool(p.get('is_activated'))
    if 'logo' in request.FILES:
        client.logo = request.FILES['logo']
    client.save()
    client.departments.set(p.getlist('department'))
    for field_def in ClientFieldDefinition.objects.filter(agency=request.agency):
        if field_def.field_type == 'multiselect':
            val = ','.join(p.getlist(f'cf_{field_def.id}'))
        else:
            val = p.get(f'cf_{field_def.id}', '').strip()
        ClientFieldValue.objects.update_or_create(
            client=client, field=field_def, defaults={'value': val}
        )
    return None


# ---------------------------------------------------------------------------
# Supplier field settings
# ---------------------------------------------------------------------------

@_require_settings_edit
@require_POST
def supplier_field_create(request, agency_slug):
    name = request.POST.get('name', '').strip()
    if name:
        SupplierFieldDefinition.objects.create(
            agency=request.agency,
            name=name,
            field_type=request.POST.get('field_type', 'text'),
            options=request.POST.get('options', '').strip(),
            required=bool(request.POST.get('required')),
            order=int(request.POST.get('order') or 0),
        )
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
def supplier_field_edit(request, agency_slug, field_id):
    field_def = get_object_or_404(SupplierFieldDefinition, pk=field_id, agency=request.agency)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            field_def.name = name
            field_def.field_type = request.POST.get('field_type', field_def.field_type)
            field_def.options = request.POST.get('options', '').strip()
            field_def.required = bool(request.POST.get('required'))
            field_def.order = int(request.POST.get('order') or 0)
            field_def.save()
        return redirect('core:preferences', agency_slug=agency_slug)
    return render(request, 'core/preferences.html', _prefs_context(request, edit_supplier_field=field_def))


@_require_settings_edit
@require_POST
def supplier_field_delete(request, agency_slug, field_id):
    get_object_or_404(SupplierFieldDefinition, pk=field_id, agency=request.agency).delete()
    return redirect('core:preferences', agency_slug=agency_slug)


# ---------------------------------------------------------------------------
# Product field settings
# ---------------------------------------------------------------------------

@_require_settings_edit
@require_POST
def product_field_create(request, agency_slug):
    name = request.POST.get('name', '').strip()
    if name:
        ProductFieldDefinition.objects.create(
            agency=request.agency,
            name=name,
            field_type=request.POST.get('field_type', 'text'),
            options=request.POST.get('options', '').strip(),
            applies_to=','.join(request.POST.getlist('applies_to')),
            required=bool(request.POST.get('required')),
        )
    return redirect('core:preferences', agency_slug=agency_slug)


@_require_settings_edit
def product_field_edit(request, agency_slug, field_id):
    field_def = get_object_or_404(ProductFieldDefinition, pk=field_id, agency=request.agency)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            field_def.name = name
            field_def.field_type = request.POST.get('field_type', field_def.field_type)
            field_def.options = request.POST.get('options', '').strip()
            field_def.applies_to = ','.join(request.POST.getlist('applies_to'))
            field_def.required = bool(request.POST.get('required'))
            field_def.save()
        return redirect('core:preferences', agency_slug=agency_slug)
    return render(request, 'core/preferences.html', _prefs_context(request, edit_product_field=field_def))


@_require_settings_edit
@require_POST
def product_field_delete(request, agency_slug, field_id):
    get_object_or_404(ProductFieldDefinition, pk=field_id, agency=request.agency).delete()
    return redirect('core:preferences', agency_slug=agency_slug)


# ---------------------------------------------------------------------------
# Suppliers
# ---------------------------------------------------------------------------

@_require_finance_view
def supplier_list(request, agency_slug):
    suppliers = (
        Supplier.objects
        .filter(agency=request.agency)
        .select_related('destination')
        .prefetch_related('departments')
        .order_by('destination__name', 'name')
    )
    return render(request, 'core/suppliers.html', {'suppliers': suppliers})


@_require_finance_edit
def supplier_create(request, agency_slug):
    if request.method == 'POST':
        error = _save_supplier(request)
        if error:
            return render(request, 'core/supplier_form.html', _supplier_form_context(request, error=error))
        return redirect('core:supplier_list', agency_slug=agency_slug)
    return render(request, 'core/supplier_form.html', _supplier_form_context(request))


@_require_finance_edit
def supplier_edit(request, agency_slug, supplier_id):
    supplier = get_object_or_404(Supplier, pk=supplier_id, agency=request.agency)
    if request.method == 'POST':
        error = _save_supplier(request, supplier=supplier)
        if error:
            return render(request, 'core/supplier_form.html', _supplier_form_context(request, supplier, error=error))
        return redirect('core:supplier_list', agency_slug=agency_slug)
    return render(request, 'core/supplier_form.html', _supplier_form_context(request, supplier))


@_require_finance_edit
@require_POST
def supplier_delete(request, agency_slug, supplier_id):
    get_object_or_404(Supplier, pk=supplier_id, agency=request.agency).delete()
    return redirect('core:supplier_list', agency_slug=agency_slug)


def _supplier_form_context(request, supplier=None, error=None):
    field_defs = SupplierFieldDefinition.objects.filter(agency=request.agency)
    custom_values = {}
    if supplier:
        for sv in supplier.custom_values.select_related('field'):
            if sv.field.field_type == 'multiselect':
                custom_values[sv.field_id] = [v.strip() for v in sv.value.split(',') if v.strip()]
            else:
                custom_values[sv.field_id] = sv.value
    hotel_photos = [(i, getattr(supplier, f'photo{i}') if supplier else None) for i in range(1, 7)]
    return {
        'target_supplier': supplier,
        'destinations': Destination.objects.filter(agency=request.agency),
        'departments': Department.objects.filter(agency=request.agency),
        'hotel_quality_options': HOTEL_QUALITY_OPTIONS,
        'accommodation_type_options': ACCOMMODATION_TYPES,
        'ranking_options': RANKING_OPTIONS,
        'interests': INTERESTS,
        'supplier_interests': supplier.get_interests() if supplier else [],
        'hotel_photos': hotel_photos,
        'field_defs': field_defs,
        'custom_values': custom_values,
        'error': error,
    }


def _save_supplier(request, supplier=None):
    p = request.POST
    name = p.get('name', '').strip()
    destination_id = p.get('destination') or None
    if not name:
        return 'El nombre del proveedor es obligatorio.'
    if not destination_id:
        return 'La destinación es obligatoria.'
    if supplier is None:
        supplier = Supplier(agency=request.agency)
    supplier.name = name
    supplier.code = p.get('code', '').strip()
    supplier.destination_id = destination_id
    supplier.website = p.get('website', '').strip()
    supplier.address = p.get('address', '').strip()
    supplier.phone_main = p.get('phone_main', '').strip()
    supplier.phone_emergency = p.get('phone_emergency', '').strip()
    supplier.description = p.get('description', '').strip()
    supplier.note = p.get('note', '').strip()
    supplier.is_hotel = bool(p.get('is_hotel'))
    supplier.interests = ','.join(p.getlist('interests'))
    supplier.hotel_quality = p.get('hotel_quality') or None
    supplier.accommodation_type = p.get('accommodation_type') or None
    def _ranking(key):
        v = p.get(key)
        return int(v) if v else None
    supplier.children_ranking = _ranking('children_ranking')
    supplier.disabled_ranking = _ranking('disabled_ranking')
    supplier.sustainability_ranking = _ranking('sustainability_ranking')
    supplier.active = bool(p.get('active'))
    if 'logo' in request.FILES:
        supplier.logo = request.FILES['logo']
    for i in range(1, 7):
        key = f'photo{i}'
        if key in request.FILES:
            setattr(supplier, key, request.FILES[key])
    supplier.save()
    supplier.departments.set(p.getlist('department'))
    for field_def in SupplierFieldDefinition.objects.filter(agency=request.agency):
        if field_def.field_type == 'multiselect':
            val = ','.join(p.getlist(f'sf_{field_def.id}'))
        else:
            val = p.get(f'sf_{field_def.id}', '').strip()
        SupplierFieldValue.objects.update_or_create(
            supplier=supplier, field=field_def, defaults={'value': val}
        )
    return None


# ---------------------------------------------------------------------------
# Destinations
# ---------------------------------------------------------------------------

@_require_products_view
def destination_list(request, agency_slug):
    destinations = (
        Destination.objects
        .filter(agency=request.agency)
        .order_by('order', 'name')
    )
    return render(request, 'core/destinations.html', {
        'destinations': destinations,
        'attractions_map': dict(ATTRACTIONS),
        'interests_map': dict(INTERESTS),
    })


def _dest_form_ctx(dest=None, error=None):
    return {
        'target_dest': dest,
        'dest_photos': [(i, getattr(dest, f'photo{i}') if dest else None) for i in range(1, 7)],
        'attractions': ATTRACTIONS,
        'interests': INTERESTS,
        'dest_attractions': dest.get_attractions() if dest else [],
        'dest_interests': dest.get_interests() if dest else [],
        'error': error,
    }


@_require_products_edit
def destination_create(request, agency_slug):
    if request.method == 'POST':
        error = _save_destination(request)
        if error:
            return render(request, 'core/destination_form.html', _dest_form_ctx(error=error))
        return redirect('core:destination_list', agency_slug=agency_slug)
    return render(request, 'core/destination_form.html', _dest_form_ctx())


@_require_products_edit
def destination_edit(request, agency_slug, dest_id):
    dest = get_object_or_404(Destination, pk=dest_id, agency=request.agency)
    if request.method == 'POST':
        error = _save_destination(request, dest=dest)
        if error:
            return render(request, 'core/destination_form.html', _dest_form_ctx(dest, error))
        return redirect('core:destination_list', agency_slug=agency_slug)
    return render(request, 'core/destination_form.html', _dest_form_ctx(dest))


@_require_products_edit
def destination_delete(request, agency_slug, dest_id):
    dest = get_object_or_404(Destination, pk=dest_id, agency=request.agency)
    suppliers = dest.suppliers.prefetch_related('services').order_by('name')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'move':
            target_id = request.POST.get('target_dest')
            target = get_object_or_404(Destination, pk=target_id, agency=request.agency)
            suppliers.update(destination=target)
            dest.delete()
            return redirect('core:destination_list', agency_slug=agency_slug)
        if action == 'delete':
            if suppliers.exists():
                return render(request, 'core/destination_delete.html', {
                    'dest': dest,
                    'suppliers': suppliers,
                    'other_dests': Destination.objects.filter(agency=request.agency).exclude(pk=dest_id),
                    'error': 'Reassign suppliers before deleting.',
                })
            dest.delete()
            return redirect('core:destination_list', agency_slug=agency_slug)

    other_dests = Destination.objects.filter(agency=request.agency).exclude(pk=dest_id).order_by('order', 'name')
    return render(request, 'core/destination_delete.html', {
        'dest': dest,
        'suppliers': suppliers,
        'other_dests': other_dests,
    })


def _save_destination(request, dest=None):
    p = request.POST
    name = p.get('name', '').strip()
    code = p.get('code', '').strip().upper()
    if not name:
        return 'El nombre del destino es obligatorio.'
    if not code:
        return 'El código es obligatorio.'
    if dest is None:
        dest = Destination(agency=request.agency)
    dest.name = name
    dest.code = code[:3]
    dest.description = p.get('description', '').strip()
    dest.min_nights = int(p.get('min_nights') or 1)
    dest.max_nights = int(p.get('max_nights') or 7)
    dest.margin_accommodation = float(p.get('margin_accommodation') or 25)
    dest.margin_services = float(p.get('margin_services') or 30)
    dest.attractions = ','.join(p.getlist('attractions'))
    dest.interests = ','.join(p.getlist('interests'))
    for i in range(1, 7):
        key = f'photo{i}'
        if key in request.FILES:
            setattr(dest, key, request.FILES[key])
    dest.save()
    return None


# ---------------------------------------------------------------------------
# PRODUCTS
# ---------------------------------------------------------------------------

def _product_form_ctx(agency, product=None, error=None):
    suppliers = Supplier.objects.filter(agency=agency, active=True).select_related('destination').order_by('destination__name', 'name')
    destinations = Destination.objects.filter(agency=agency).order_by('name')
    field_defs = ProductFieldDefinition.objects.filter(agency=agency)
    custom_values = {}
    if product:
        for pv in product.custom_values.select_related('field'):
            if pv.field.field_type == 'multiselect':
                custom_values[pv.field_id] = [v.strip() for v in pv.value.split(',') if v.strip()]
            else:
                custom_values[pv.field_id] = pv.value
    return {
        'product': product,
        'suppliers': suppliers,
        'destinations': destinations,
        'product_types': PRODUCT_TYPES,
        'tour_timing_options': TOUR_TIMING,
        'selected_timing': product.get_tour_timing() if product else [],
        'transfer_modes': TRANSFER_MODES,
        'selected_transfer_mode': product.get_transfer_mode() if product else [],
        'service_modes': SERVICE_MODES,
        'selected_service_mode': product.get_service_mode() if product else [],
        'attractions': ATTRACTIONS,
        'interests': INTERESTS,
        'prod_attractions': product.get_attractions() if product else [],
        'prod_interests': product.get_interests() if product else [],
        'product_photos': [(i, getattr(product, f'photo{i}') if product else None) for i in range(1, 7)],
        'field_defs': field_defs,
        'custom_values': custom_values,
        'error': error,
    }


@login_required
def product_list(request, agency_slug):
    supplier_id = request.GET.get('supplier')
    q = request.GET.get('q', '').strip()
    products = Product.objects.filter(agency=request.agency).select_related('supplier__destination')
    if supplier_id:
        products = products.filter(supplier_id=supplier_id)
    if q:
        products = products.filter(name__icontains=q)
    products = products.order_by('supplier__name', 'order', 'name')
    suppliers = Supplier.objects.filter(agency=request.agency, active=True).select_related('destination').order_by('destination__name', 'name')
    destinations = Destination.objects.filter(agency=request.agency).order_by('name')
    return render(request, 'core/products.html', {
        'products': products,
        'suppliers': suppliers,
        'destinations': destinations,
        'selected_supplier': supplier_id or '',
        'q': q,
        'product_types_map': dict(PRODUCT_TYPES),
    })


@login_required
def product_create(request, agency_slug):
    error = None
    if request.method == 'POST':
        error = _save_product(request)
        if error is None:
            return redirect('core:product_list', agency_slug=agency_slug)
    ctx = _product_form_ctx(request.agency, error=error)
    return render(request, 'core/product_form.html', ctx)


@login_required
def product_edit(request, agency_slug, product_id):
    product = get_object_or_404(Product, pk=product_id, agency=request.agency)
    error = None
    if request.method == 'POST':
        error = _save_product(request, product)
        if error is None:
            return redirect('core:product_list', agency_slug=agency_slug)
    ctx = _product_form_ctx(request.agency, product=product, error=error)
    return render(request, 'core/product_form.html', ctx)


@login_required
def product_delete(request, agency_slug, product_id):
    product = get_object_or_404(Product, pk=product_id, agency=request.agency)
    if request.method == 'POST':
        product.delete()
    return redirect('core:product_list', agency_slug=agency_slug)


def _save_product(request, product=None):
    p = request.POST
    name = p.get('name', '').strip()
    supplier_id = p.get('supplier', '').strip()
    product_type = p.get('product_type', '').strip()
    if not name:
        return 'El nombre del producto es obligatorio.'
    if not supplier_id:
        return 'El proveedor es obligatorio.'
    if not product_type:
        return 'El tipo de producto es obligatorio.'
    try:
        supplier = Supplier.objects.get(pk=supplier_id, agency=request.agency)
    except Supplier.DoesNotExist:
        return 'Proveedor no válido.'
    if product is None:
        product = Product(agency=request.agency)
    product.supplier = supplier
    product.name = name
    product.product_type = product_type
    product.description = p.get('description', '').strip()
    product.note = p.get('note', '').strip()
    product.active = p.get('active') == 'on'
    product.start = p.get('start', '').strip()
    product.end = p.get('end', '').strip()
    product.transfer_mode = ','.join(p.getlist('transfer_mode'))
    product.service_mode = ','.join(p.getlist('service_mode'))
    product.tour_timing = ','.join(p.getlist('tour_timing'))
    product.attractions = ','.join(p.getlist('attractions'))
    product.interests = ','.join(p.getlist('interests'))
    for i in range(1, 7):
        key = f'photo{i}'
        if key in request.FILES:
            setattr(product, key, request.FILES[key])
    product.save()
    for field_def in ProductFieldDefinition.objects.filter(agency=request.agency):
        if field_def.field_type == 'multiselect':
            val = ','.join(p.getlist(f'pf_{field_def.id}'))
        else:
            val = p.get(f'pf_{field_def.id}', '').strip()
        ProductFieldValue.objects.update_or_create(
            product=product, field=field_def, defaults={'value': val}
        )
    return None


# ---------------------------------------------------------------------------
# RATES
# ---------------------------------------------------------------------------

def _rate_redirect(agency_slug, supplier_id=None, dest_id=None):
    url = reverse('core:rate_list', kwargs={'agency_slug': agency_slug})
    params = []
    if dest_id:
        params.append(f'dest={dest_id}')
    if supplier_id:
        params.append(f'supplier={supplier_id}')
    if params:
        url += '?' + '&'.join(params)
    return redirect(url)


@login_required
def rate_list(request, agency_slug):
    dest_id     = request.GET.get('dest', '')
    supplier_id = request.GET.get('supplier', '')
    page_num    = request.GET.get('page', 1)

    products_qs = (
        Product.objects
        .filter(agency=request.agency, active=True)
        .select_related('supplier__destination')
        .prefetch_related(
            Prefetch('rate_periods',
                queryset=RatePeriod.objects
                    .filter(agency=request.agency)
                    .select_related('rate_group')
                    .prefetch_related(
                        Prefetch('lines',
                            queryset=RateLine.objects
                                .select_related('rate_item')
                                .order_by('pk'))
                    )
                    .order_by('rate_group__name', '-created_at')
            )
        )
        .order_by('supplier__destination__name', 'supplier__name', 'name')
    )

    if dest_id:
        products_qs = products_qs.filter(supplier__destination_id=dest_id)
    if supplier_id:
        products_qs = products_qs.filter(supplier_id=supplier_id)
    else:
        products_qs = products_qs.none()

    destinations = Destination.objects.filter(agency=request.agency).order_by('name')
    suppliers    = (Supplier.objects.filter(agency=request.agency, active=True)
                    .select_related('destination')
                    .order_by('destination__name', 'name'))

    # Rate groups per supplier → JSON for the period modal
    rg_qs = (RateGroup.objects.filter(agency=request.agency)
             .values('id', 'name', 'supplier_id').order_by('name'))
    rate_groups_by_supplier = {}
    for rg in rg_qs:
        rate_groups_by_supplier.setdefault(str(rg['supplier_id']), []).append(
            {'id': rg['id'], 'name': rg['name']}
        )

    paginator = Paginator(products_qs, 10)
    page      = paginator.get_page(page_num)

    return render(request, 'core/rates.html', {
        'page':              page,
        'destinations':      destinations,
        'suppliers':         suppliers,
        'selected_dest':     dest_id,
        'selected_supplier': supplier_id,
        'room_types':        ROOM_TYPES,
        'pax_bases':         PAX_BASES,
        'rate_statuses':     RATE_STATUS,
        'pricing_types':     PRICING_TYPE,
        'product_types_map': dict(PRODUCT_TYPES),
        'rate_groups_json':  json.dumps(rate_groups_by_supplier),
        'room_types_json':   json.dumps(ROOM_TYPES),
        'pax_bases_json':    json.dumps(PAX_BASES),
    })


@login_required
@require_POST
def rate_period_create(request, agency_slug):
    product = get_object_or_404(Product, pk=request.POST.get('product_id'), agency=request.agency)
    rate_group = _resolve_rate_group(request, product.supplier)
    RatePeriod.objects.create(
        agency=request.agency, product=product, rate_group=rate_group,
        date_from=request.POST.get('date_from'),
        date_to=request.POST.get('date_to'),
        note=request.POST.get('note', '').strip(),
    )
    return _rate_redirect(agency_slug, product.supplier_id, request.POST.get('dest_id'))


@login_required
def rate_period_edit(request, agency_slug, period_id):
    period = get_object_or_404(RatePeriod, pk=period_id, agency=request.agency)
    if request.method == 'POST':
        period.date_from  = request.POST.get('date_from', period.date_from)
        period.date_to    = request.POST.get('date_to',   period.date_to)
        period.note       = request.POST.get('note', '').strip()
        period.rate_group = _resolve_rate_group(request, period.product.supplier)
        period.save()
        return _rate_redirect(agency_slug, period.product.supplier_id, request.POST.get('dest_id'))
    return redirect('core:rate_list', agency_slug=agency_slug)


@login_required
@require_POST
def rate_period_delete(request, agency_slug, period_id):
    period = get_object_or_404(RatePeriod, pk=period_id, agency=request.agency)
    supplier_id = period.product.supplier_id
    dest_id     = period.product.supplier.destination_id
    period.delete()
    return _rate_redirect(agency_slug, supplier_id, dest_id)


@login_required
@require_POST
def rate_line_create(request, agency_slug, period_id):
    period   = get_object_or_404(RatePeriod, pk=period_id, agency=request.agency)
    item_id  = request.POST.get('rate_item_id', '').strip()
    new_name = request.POST.get('new_item_name', '').strip()

    if new_name:
        rate_item = RateItem.objects.create(
            agency=request.agency, name=new_name,
            tax=request.POST.get('tax', 0) or 0,
            commission=request.POST.get('commission', 0) or 0,
            markup=request.POST.get('markup', 0) or 0,
            status=request.POST.get('status', 'ACTIVE'),
            pricing_type=request.POST.get('pricing_type', 'PAX'),
            note=request.POST.get('item_note', ''),
        )
    elif item_id:
        rate_item = get_object_or_404(RateItem, pk=item_id, agency=request.agency)
    else:
        return _rate_redirect(agency_slug, period.product.supplier_id)

    RateLine.objects.create(
        rate_period=period,
        rate_item=rate_item,
        bases=','.join(request.POST.getlist('bases')),
        cost=request.POST.get('cost', 0) or 0,
        rack=request.POST.get('rack', '').strip() or None,
    )
    return _rate_redirect(agency_slug, period.product.supplier_id, request.POST.get('dest_id'))


@login_required
@require_POST
def rate_line_delete(request, agency_slug, line_id):
    line = get_object_or_404(RateLine, pk=line_id, rate_period__agency=request.agency)
    supplier_id = line.rate_period.product.supplier_id
    dest_id     = line.rate_period.product.supplier.destination_id
    line.delete()
    return _rate_redirect(agency_slug, supplier_id, dest_id)


@login_required
def rate_item_search(request, agency_slug):
    q     = request.GET.get('q', '').strip()
    items = RateItem.objects.filter(agency=request.agency)
    if q:
        items = items.filter(name__icontains=q)
    return JsonResponse({'items': [
        {'id': i.pk, 'name': i.name, 'tax': str(i.tax), 'commission': str(i.commission),
         'markup': str(i.markup), 'status': i.status, 'pricing_type': i.pricing_type, 'note': i.note}
        for i in items[:12]
    ]})


def _resolve_rate_group(request, supplier):
    new_name = request.POST.get('new_group_name', '').strip()
    group_id = request.POST.get('rate_group', '').strip()
    if new_name:
        group, _ = RateGroup.objects.get_or_create(
            agency=request.agency, supplier=supplier, name=new_name)
        return group
    if group_id:
        return get_object_or_404(RateGroup, pk=group_id, agency=request.agency)
    return None
