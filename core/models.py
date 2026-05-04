from django.db import models
from django.contrib.auth.models import AbstractUser
import django.utils.timezone
from django_countries.fields import CountryField

# ---------------------------------------------------------------------------
# CHOICES / CONSTANTS
# ---------------------------------------------------------------------------

THEMES = [
    ("premium", "Premium & Sunset"),
    ("sea", "Sea & Nature"),
    ("adventure", "Adventure & Jungle"),
    ("classic", "Classic"),
]

ATTRACTIONS = [
    ("CITY", "City"),
    ("FALLS", "Falls"),
    ("MOUNTAINS", "Mountains"),
    ("COUNTRYSIDE", "Countryside"),
    ("GLACIERS", "Glaciers"),
    ("WILDLIFE", "Wildlife"),
    ("BEACH", "Beach"),
    ("LAKES", "Lakes"),
    ("FOREST", "Forest"),
    ("DESERT", "Desert"),
    ("ISLANDS", "Islands"),
    ("PARKS", "Historical Sites"),
    ("HISTORICAL", "Beach"),
]

INTERESTS = [
    ("FOOD", "Food & Gastronomy"),
    ("WINE", "Wine & Vineyards"),
    ("MUSIC", "Music"),
    ("ART", "Art"),
    ("TREKKING", "Trekking"),
    ("ADVENTURE", "Adventure"),
    ("SPORTS", "Sports"),
    ("ACTIVE", "Active Activities"),
    ("RELAXING", "Relaxing"),
    ("WELLNESS", "Wellness & Spa"),
    ("LANDSCAPES", "Landscapes"),
    ("NATURE", "Nature"),
    ("CULTURE", "Culture"),
    ("HISTORY", "History"),
    ("NIGHTLIFE", "Nightlife"),
    ("SHOPPING", "Shopping"),
    ("FAMILY", "Family Friendly"),
    ("ROMANTIC", "Romantic"),
    ("LUXURY", "Luxury"),
    ("REMOTE", "Remote Location"),
]

RANKING_OPTIONS = [(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")]

HOTEL_QUALITY_OPTIONS = [
    ("1*", "1*"),
    ("1* Superior", "1* Superior"),
    ("2**", "2**"),
    ("2** Superior", "2** Superior"),
    ("3***", "3***"),
    ("3*** Superior", "3*** Superior"),
    ("4****", "4****"),
    ("4**** Superior", "4**** Superior"),
    ("5*****", "5*****"),
    ("5***** Lux", "5***** Lux"),
]

PRODUCT_TYPES = [
    ("HOTEL", "Hotel"),
    ("TOUR", "Tour"),
    ("EXPERIENCE", "Experience"),
    ("TRANSFER", "Transfer"),
    ("PACKAGE", "Package"),
    ("INFORMATION", "Information"),
    ("ITEM", "Item"),
]

ACCOMMODATION_TYPES = [
    ("HOTEL", "Hotel"),
    ("BOUTIQUE_HOTEL", "Boutique Hotel"),
    ("RESORT", "Resort"),
    ("LODGE", "Lodge"),
    ("GUESTHOUSE", "Guesthouse"),
    ("HOSTEL", "Hostel"),
    ("BED_BREAKFAST", "Bed & Breakfast"),
    ("APARTMENT", "Apartment / Vacation Rental"),
    ("VILLA", "Villa"),
    ("CABIN", "Cabin"),
    ("CHALET", "Chalet"),
    ("GLAMPING", "Glamping"),
    ("CAMPING", "Camping"),
    ("REFUGE", "Mountain Hut / Refuge"),
    ("RANCH", "Ranch / Farm Stay"),
    ("COUNTRY_HOUSE", "Country House"),
    ("INN", "Inn"),
    ("MOTEL", "Motel"),
    ("ECO_LODGE", "Eco Lodge"),
    ("WINE_HOTEL", "Winery Stay"),
    ("LUXURY_TENT", "Luxury Tent"),
]

FCU_OPTIONS = [
    ("Group", "Group"),
    ("Person", "Person"),
]

ROOM_TYPES = [
    ('SGL', 'Single Room'),
    ('DBL', 'Double Room'),
    ('TWN', 'Twin Room'),
    ('TPL', 'Triple Room'),
    ('QPL', 'Quadruple Room'),
    ('OTH', 'Other occupancy'),
]
PAX_BASES = [('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6')]
RATE_STATUS = [('ACTIVE', 'Active'), ('INACTIVE', 'Inactive'), ('DRAFT', 'Draft')]
PRICING_TYPE = [('PAX', 'Per passenger'), ('GROUP', 'Per group')]

TRIP_STATUS = [
    ("draft", "Draft"),
    ("published", "Published"),
    ("archived", "Archived"),
]

TOUR_TIMING = [
    ("AM", "Morning"),
    ("PM", "Afternoon"),
    ("Night", "Evening"),
]

TRANSFER_MODES = [
    ("PLANE", "Plane"),
    ("TRAIN", "Train"),
    ("BUS", "Bus"),
    ("CAR", "Car"),
]

SERVICE_MODES = [
    ("SHARED", "Shared"),
    ("PRIVATE", "Private"),
]

CLIENT_FIELD_TYPES = [
    ('text', 'Free text'),
    ('select', 'Single choice'),
    ('multiselect', 'Multiple choice'),
]

SECTIONS = [
    ("trips", "Trips"),
    ("products", "Products"),
    ("finance", "Finance"),
    ("reports", "Reports"),
    ("settings", "Settings"),
]

PASTEL_COLORS = [
    "#D64C6F", "#D4872F", "#8BAD2E", "#2E9E7C",
    "#3A7FBF", "#7B5EA7", "#C94FA0", "#3BAD6A",
    "#C4622D", "#5B72C4", "#2BA8A8", "#A85C72",
    "#8A9D2B", "#C44A4A", "#2B8A7A", "#B58A2B",
]


def next_pastel_for_agency(agency_id):
    count = User.objects.filter(agency_id=agency_id).count()
    return PASTEL_COLORS[count % len(PASTEL_COLORS)]


# ---------------------------------------------------------------------------
# AGENCY
# ---------------------------------------------------------------------------

class Agency(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    subdomain = models.CharField(max_length=100, blank=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)

    theme = models.CharField(choices=THEMES, max_length=20, default='premium')

    color_primary = models.CharField(max_length=7, default='#7F77DD')
    color_secondary = models.CharField(max_length=7, default='#D85A30')
    color_accent = models.CharField(max_length=7, default='#EF9F27')
    color_dark = models.CharField(max_length=7, default='#1E1640')
    color_card_bg = models.CharField(max_length=7, default='#EEEDFE')

    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = 'Agency'
        verbose_name_plural = 'Agencies'


# ---------------------------------------------------------------------------
# DEPARTMENT
# ---------------------------------------------------------------------------

class Department(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='departments')
    name = models.CharField(max_length=64)

    class Meta:
        unique_together = [('agency', 'name')]
        ordering = ['name']
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'

    def __str__(self):
        return self.name


# ---------------------------------------------------------------------------
# CLIENT CATEGORY
# ---------------------------------------------------------------------------

class ClientCategory(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='client_categories')
    name = models.CharField(max_length=64)
    code = models.CharField(max_length=8)

    class Meta:
        unique_together = [('agency', 'code')]
        ordering = ['name']
        verbose_name = 'Client Category'
        verbose_name_plural = 'Client Categories'

    def __str__(self):
        return f"{self.code} - {self.name}"


# ---------------------------------------------------------------------------
# CLIENT
# ---------------------------------------------------------------------------

class Client(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='clients')
    name = models.CharField(max_length=64)
    is_activated = models.BooleanField(default=True)
    logo = models.ImageField(upload_to='clients/', blank=True, null=True)
    website = models.CharField(max_length=200, blank=True, default='')
    address = models.TextField(blank=True, default='')
    phone_main = models.CharField(max_length=32, blank=True, default='')
    phone_emergency = models.CharField(max_length=32, blank=True, default='')
    country = CountryField(blank=True, null=True)
    departments = models.ManyToManyField(
        Department, blank=True, related_name='clients'
    )
    category = models.ForeignKey(
        ClientCategory, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='clients'
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Client'
        verbose_name_plural = 'Clients'

    def __str__(self):
        return self.name


# ---------------------------------------------------------------------------
# CLIENT FIELD DEFINITION
# ---------------------------------------------------------------------------

class ClientFieldDefinition(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='client_field_defs')
    name = models.CharField(max_length=64)
    field_type = models.CharField(choices=CLIENT_FIELD_TYPES, max_length=16, default='text')
    options = models.TextField(blank=True, default='')
    required = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Client Field Definition'

    def __str__(self):
        return f"{self.name} ({self.get_field_type_display()})"

    def get_options(self):
        return [o.strip() for o in self.options.splitlines() if o.strip()]


# ---------------------------------------------------------------------------
# CLIENT FIELD VALUE
# ---------------------------------------------------------------------------

class ClientFieldValue(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='custom_values')
    field = models.ForeignKey(ClientFieldDefinition, on_delete=models.CASCADE, related_name='values')
    value = models.TextField(blank=True, default='')

    class Meta:
        unique_together = [('client', 'field')]
        verbose_name = 'Client Field Value'


# ---------------------------------------------------------------------------
# USER
# ---------------------------------------------------------------------------

class User(AbstractUser):
    agency = models.ForeignKey(
        Agency, on_delete=models.CASCADE,
        related_name='users', null=True, blank=True
    )
    is_agency_admin = models.BooleanField(default=False)
    is_activated = models.BooleanField(default=True)
    can_manage_users = models.BooleanField(default=False)
    departments = models.ManyToManyField(
        Department, blank=True, related_name='users'
    )
    color = models.CharField(max_length=7, default='#FFB3BA')

    class Meta:
        ordering = ['username']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.agency})"

    def has_section_permission(self, section, require_edit=False):
        if self.is_superuser or self.is_agency_admin:
            return True
        perm = self.section_permissions.filter(section=section).first()
        if perm is None:
            return False
        return perm.can_edit if require_edit else perm.can_view

    def can_access_admin(self):
        if self.is_superuser or self.is_agency_admin:
            return True
        return self.section_permissions.filter(can_edit=True).exists()

    @property
    def perm_map(self):
        result = {s: None for s, _ in SECTIONS}
        for p in self.section_permissions.all():
            result[p.section] = p
        return result

    @property
    def initials(self):
        f, l = self.first_name[:1].upper(), self.last_name[:1].upper()
        if f and l:
            return f + l
        return (self.first_name or self.last_name or self.username)[:3].upper()


# ---------------------------------------------------------------------------
# USER PERMISSION
# ---------------------------------------------------------------------------

class UserPermission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='section_permissions')
    section = models.CharField(choices=SECTIONS, max_length=16)
    can_view = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)

    class Meta:
        unique_together = [('user', 'section')]
        verbose_name = 'User Permission'
        verbose_name_plural = 'User Permissions'

    def __str__(self):
        return f"{self.user.username} — {self.section}"


# ---------------------------------------------------------------------------
# DESTINATION
# ---------------------------------------------------------------------------

class Destination(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='destinations')
    code = models.CharField(max_length=3)
    name = models.CharField(max_length=64)
    description = models.TextField(blank=True)

    photo1 = models.ImageField(upload_to='destinations/photos/', blank=True, null=True)
    photo2 = models.ImageField(upload_to='destinations/photos/', blank=True, null=True)
    photo3 = models.ImageField(upload_to='destinations/photos/', blank=True, null=True)
    photo4 = models.ImageField(upload_to='destinations/photos/', blank=True, null=True)
    photo5 = models.ImageField(upload_to='destinations/photos/', blank=True, null=True)
    photo6 = models.ImageField(upload_to='destinations/photos/', blank=True, null=True)

    attractions = models.TextField(blank=True, default='')
    interests = models.TextField(blank=True, default='')

    min_nights = models.PositiveSmallIntegerField(default=1)
    max_nights = models.PositiveSmallIntegerField(default=7)

    margin_accommodation = models.FloatField(default=25.0, verbose_name='Accommodation margin %')
    margin_services = models.FloatField(default=30.0, verbose_name='Services margin %')

    order = models.PositiveSmallIntegerField(default=0)

    def get_attractions(self):
        return [v for v in self.attractions.split(',') if v]

    def get_interests(self):
        return [v for v in self.interests.split(',') if v]

    def __str__(self):
        return f"{self.agency.slug} — {self.name}"

    class Meta:
        ordering = ['order', 'name']
        unique_together = [('agency', 'code')]


# ---------------------------------------------------------------------------
# SUPPLIER
# ---------------------------------------------------------------------------

class Supplier(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='suppliers')
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name='suppliers')

    code = models.CharField(max_length=6)
    name = models.CharField(max_length=64)
    description = models.TextField(blank=True)

    is_hotel = models.BooleanField(default=False)
    photo1 = models.ImageField(upload_to='suppliers/photos/', blank=True, null=True)
    photo2 = models.ImageField(upload_to='suppliers/photos/', blank=True, null=True)
    photo3 = models.ImageField(upload_to='suppliers/photos/', blank=True, null=True)
    photo4 = models.ImageField(upload_to='suppliers/photos/', blank=True, null=True)
    photo5 = models.ImageField(upload_to='suppliers/photos/', blank=True, null=True)
    photo6 = models.ImageField(upload_to='suppliers/photos/', blank=True, null=True)

    children_ranking = models.PositiveSmallIntegerField(choices=RANKING_OPTIONS, blank=True, null=True)
    disabled_ranking = models.PositiveSmallIntegerField(choices=RANKING_OPTIONS, blank=True, null=True)
    sustainability_ranking = models.PositiveSmallIntegerField(choices=RANKING_OPTIONS, blank=True, null=True)

    hotel_quality = models.CharField(choices=HOTEL_QUALITY_OPTIONS, max_length=64, blank=True, null=True)
    accommodation_type = models.CharField(choices=ACCOMMODATION_TYPES, max_length=32, blank=True, null=True)
    interests = models.TextField(blank=True, default='')

    def get_interests(self):
        return [v for v in self.interests.split(',') if v]

    departments = models.ManyToManyField(Department, blank=True, related_name='suppliers')
    logo = models.ImageField(upload_to='suppliers/', blank=True, null=True)
    website = models.CharField(max_length=200, blank=True, default='')
    address = models.TextField(blank=True, default='')
    phone_main = models.CharField(max_length=32, blank=True, default='')
    phone_emergency = models.CharField(max_length=32, blank=True, default='')

    note = models.CharField(max_length=500, blank=True, default='')
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.destination.name})"

    class Meta:
        ordering = ['name']


# ---------------------------------------------------------------------------
# SUPPLIER FIELD DEFINITION
# ---------------------------------------------------------------------------

class SupplierFieldDefinition(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='supplier_field_defs')
    name = models.CharField(max_length=64)
    field_type = models.CharField(choices=CLIENT_FIELD_TYPES, max_length=16, default='text')
    options = models.TextField(blank=True, default='')
    required = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Supplier Field Definition'

    def __str__(self):
        return f"{self.name} ({self.get_field_type_display()})"

    def get_options(self):
        return [o.strip() for o in self.options.splitlines() if o.strip()]


# ---------------------------------------------------------------------------
# SUPPLIER FIELD VALUE
# ---------------------------------------------------------------------------

class SupplierFieldValue(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='custom_values')
    field = models.ForeignKey(SupplierFieldDefinition, on_delete=models.CASCADE, related_name='values')
    value = models.TextField(blank=True, default='')

    class Meta:
        unique_together = [('supplier', 'field')]
        verbose_name = 'Supplier Field Value'


# ---------------------------------------------------------------------------
# PRODUCT
# ---------------------------------------------------------------------------

class Product(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='products')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='products')

    name = models.CharField(max_length=64)
    product_type = models.CharField(choices=PRODUCT_TYPES, max_length=16)
    description = models.TextField(blank=True)

    start = models.CharField(max_length=120, blank=True, default='')
    end = models.CharField(max_length=120, blank=True, default='')

    photo1 = models.ImageField(upload_to='products/', blank=True, null=True)
    photo2 = models.ImageField(upload_to='products/', blank=True, null=True)
    photo3 = models.ImageField(upload_to='products/', blank=True, null=True)
    photo4 = models.ImageField(upload_to='products/', blank=True, null=True)
    photo5 = models.ImageField(upload_to='products/', blank=True, null=True)
    photo6 = models.ImageField(upload_to='products/', blank=True, null=True)

    transfer_mode = models.TextField(blank=True, default='')
    service_mode = models.TextField(blank=True, default='')

    tour_timing = models.TextField(blank=True, default='')
    attractions = models.TextField(blank=True, default='')
    interests = models.TextField(blank=True, default='')

    note = models.CharField(max_length=500, blank=True, default='')
    active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    def get_transfer_mode(self):
        return [m for m in self.transfer_mode.split(',') if m]

    def get_service_mode(self):
        return [m for m in self.service_mode.split(',') if m]

    def get_tour_timing(self):
        return [t for t in self.tour_timing.split(',') if t]

    def get_attractions(self):
        return [a for a in self.attractions.split(',') if a]

    def get_interests(self):
        return [i for i in self.interests.split(',') if i]

    def __str__(self):
        return f"{self.supplier.name} — {self.name}"

    class Meta:
        ordering = ['order', 'name']


# ---------------------------------------------------------------------------
# PRODUCT FIELD DEFINITION
# ---------------------------------------------------------------------------

class ProductFieldDefinition(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='product_field_defs')
    name = models.CharField(max_length=64)
    field_type = models.CharField(choices=CLIENT_FIELD_TYPES, max_length=16, default='text')
    options = models.TextField(blank=True, default='')
    applies_to = models.TextField(blank=True, default='')
    required = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Product Field Definition'

    def __str__(self):
        return f"{self.name} ({self.get_field_type_display()})"

    def get_options(self):
        return [o.strip() for o in self.options.splitlines() if o.strip()]

    def get_applies_to(self):
        return [t for t in self.applies_to.split(',') if t]


# ---------------------------------------------------------------------------
# PRODUCT FIELD VALUE
# ---------------------------------------------------------------------------

class ProductFieldValue(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='custom_values')
    field = models.ForeignKey(ProductFieldDefinition, on_delete=models.CASCADE, related_name='values')
    value = models.TextField(blank=True, default='')

    class Meta:
        unique_together = [('product', 'field')]
        verbose_name = 'Product Field Value'


# ---------------------------------------------------------------------------
# RATE GROUP
# ---------------------------------------------------------------------------

class RateGroup(models.Model):
    agency   = models.ForeignKey(Agency,   on_delete=models.CASCADE, related_name='rate_groups')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='rate_groups')
    name     = models.CharField(max_length=120)
    order    = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['order', 'name']


# ---------------------------------------------------------------------------
# RATE ITEM  (reusable cost component, shareable across products)
# ---------------------------------------------------------------------------

class RateItem(models.Model):
    agency       = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='rate_items')
    name         = models.CharField(max_length=120)
    tax          = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    commission   = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    markup       = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    status       = models.CharField(max_length=10, choices=RATE_STATUS, default='ACTIVE')
    pricing_type = models.CharField(max_length=5,  choices=PRICING_TYPE, default='PAX')
    note         = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


# ---------------------------------------------------------------------------
# RATE PERIOD
# ---------------------------------------------------------------------------

class RatePeriod(models.Model):
    agency     = models.ForeignKey(Agency,    on_delete=models.CASCADE, related_name='rate_periods')
    product    = models.ForeignKey(Product,   on_delete=models.CASCADE, related_name='rate_periods')
    rate_group = models.ForeignKey(RateGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='periods')
    date_from  = models.DateField()
    date_to    = models.DateField()
    note       = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # backward-compat for ItineraryItem.effective_cost / effective_price
    @property
    def cost(self):
        first = self.lines.select_related('rate_item').first()
        return float(first.cost) if first else 0

    @property
    def sell_price(self):
        first = self.lines.select_related('rate_item').first()
        if not first:
            return 0
        return round(float(first.cost) * (1 + float(first.rate_item.markup) / 100), 2)

    def __str__(self):
        return f"{self.product} ({self.date_from} – {self.date_to})"

    class Meta:
        ordering = ['-created_at']


# ---------------------------------------------------------------------------
# RATE LINE
# ---------------------------------------------------------------------------

class RateLine(models.Model):
    rate_period = models.ForeignKey(RatePeriod, on_delete=models.CASCADE,  related_name='lines')
    rate_item   = models.ForeignKey(RateItem,   on_delete=models.PROTECT,  related_name='rate_lines')
    bases       = models.TextField(blank=True)   # comma-separated: "SGL,DBL" or "1,2,3"
    cost        = models.DecimalField(max_digits=10, decimal_places=2)
    rack        = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def get_bases(self):
        return [b.strip() for b in self.bases.split(',') if b.strip()]

    def __str__(self):
        return f"{self.rate_item.name} ({self.bases})"


# ---------------------------------------------------------------------------
# TRIP
# ---------------------------------------------------------------------------

class Trip(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='trips')

    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    destinations = models.ManyToManyField(Destination, related_name='trips', blank=True)

    reference_date = models.DateField(verbose_name='Trip date')
    duration_days = models.PositiveSmallIntegerField(default=1)

    base_price = models.FloatField(default=0)
    final_price = models.FloatField(default=0)

    status = models.CharField(choices=TRIP_STATUS, max_length=16, default='draft')
    cover_image = models.ImageField(upload_to='trips/', blank=True, null=True)

    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_trips'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.agency.slug} — {self.name}"

    class Meta:
        ordering = ['-created_at']


# ---------------------------------------------------------------------------
# ITINERARY DAY
# ---------------------------------------------------------------------------

class ItineraryDay(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='days')
    day_number = models.PositiveSmallIntegerField()
    destination = models.ForeignKey(
        Destination, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='itinerary_days'
    )
    title = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.trip.name} — Day {self.day_number}"

    class Meta:
        ordering = ['day_number']
        unique_together = [('trip', 'day_number')]


# ---------------------------------------------------------------------------
# ITINERARY ITEM
# ---------------------------------------------------------------------------

class ItineraryItem(models.Model):
    day = models.ForeignKey(ItineraryDay, on_delete=models.CASCADE, related_name='items')

    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='itinerary_items'
    )

    name = models.CharField(max_length=120)
    product_type = models.CharField(choices=PRODUCT_TYPES, max_length=16)
    description = models.TextField(blank=True)

    rate_period = models.ForeignKey(
        RatePeriod, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='generated_items',
        verbose_name='Source rate period'
    )

    cost_override = models.FloatField(null=True, blank=True)
    price_override = models.FloatField(null=True, blank=True)

    fcu = models.CharField(choices=FCU_OPTIONS, max_length=16, default='Person')
    included = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    @property
    def effective_cost(self):
        if self.cost_override is not None:
            return self.cost_override
        if self.rate_period:
            return self.rate_period.cost
        return 0

    @property
    def effective_price(self):
        if self.price_override is not None:
            return self.price_override
        if self.rate_period:
            return self.rate_period.sell_price
        return 0

    def __str__(self):
        return f"{self.day} — {self.name}"

    class Meta:
        ordering = ['order']


# ---------------------------------------------------------------------------
# ONBOARDING HELPER
# ---------------------------------------------------------------------------

def onboard_agency(new_agency, base_slug='base'):
    try:
        base = Agency.objects.get(slug=base_slug)
    except Agency.DoesNotExist:
        raise ValueError(
            f"No agency found with slug '{base_slug}'. "
            f"Make sure the agency exists."
        )

    destination_map = {}

    for d in Destination.objects.filter(agency=base):
        new_dest = Destination.objects.create(
            agency=new_agency, code=d.code, name=d.name, description=d.description,
            pic1_url=d.pic1_url, pic2_url=d.pic2_url, pic3_url=d.pic3_url,
            children_ranking=d.children_ranking, disabled_ranking=d.disabled_ranking,
            sustainability_ranking=d.sustainability_ranking,
            attractions=d.attractions, interests=d.interests,
            min_nights=d.min_nights, max_nights=d.max_nights,
            margin_accommodation=d.margin_accommodation,
            margin_services=d.margin_services, order=d.order,
        )
        destination_map[d.id] = new_dest

    supplier_map = {}

    for s in Supplier.objects.filter(agency=base):
        new_supplier = Supplier.objects.create(
            agency=new_agency, destination=destination_map[s.destination_id],
            code=s.code, name=s.name, description=s.description,
            pic1_url=s.pic1_url, pic2_url=s.pic2_url, pic3_url=s.pic3_url,
            children_ranking=s.children_ranking, disabled_ranking=s.disabled_ranking,
            sustainability_ranking=s.sustainability_ranking,
            attractions=s.attractions, interests=s.interests,
            hotel_quality=s.hotel_quality, note=s.note, order=s.order,
        )
        supplier_map[s.id] = new_supplier

    product_map = {}

    for prd in Product.objects.filter(agency=base):
        new_product = Product.objects.create(
            agency=new_agency, supplier=supplier_map[prd.supplier_id],
            name=prd.name, product_type=prd.product_type, description=prd.description,
            tour_timing=prd.tour_timing, note=prd.note, order=prd.order,
        )
        product_map[prd.id] = new_product

    for rp in RatePeriod.objects.filter(agency=base):
        RatePeriod.objects.create(
            agency=new_agency, product=product_map[rp.product_id],
            date_from=rp.date_from, date_to=rp.date_to, note=rp.note,
        )

    return new_agency
