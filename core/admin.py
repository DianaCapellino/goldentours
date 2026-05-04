from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    Agency, User, Destination, Supplier, Product,
    RateGroup, RateItem, RatePeriod, RateLine,
    Trip, ItineraryDay, ItineraryItem,
)


@admin.register(Agency)
class AgencyAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'theme', 'active', 'created_at')
    list_filter = ('theme', 'active')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    fieldsets = (
        (None, {'fields': ('name', 'slug', 'subdomain', 'logo', 'active')}),
        ('Theme', {'fields': ('theme', 'color_primary', 'color_secondary', 'color_accent', 'color_dark', 'color_card_bg')}),
    )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'agency', 'is_agency_admin', 'is_staff')
    list_filter = ('agency', 'is_agency_admin', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Agency', {'fields': ('agency', 'is_agency_admin')}),
    )


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'agency', 'min_nights', 'max_nights', 'order')
    list_filter = ('agency',)
    search_fields = ('name', 'code')
    ordering = ('agency', 'order', 'name')


class RateLineInline(admin.TabularInline):
    model = RateLine
    extra = 1
    fields = ('rate_item', 'bases', 'cost', 'rack')


class RatePeriodInline(admin.TabularInline):
    model = RatePeriod
    extra = 1
    fields = ('rate_group', 'date_from', 'date_to', 'note')


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'destination', 'hotel_quality', 'is_hotel', 'active')
    list_filter = ('agency', 'destination', 'active', 'hotel_quality')
    search_fields = ('name', 'code')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'supplier', 'product_type', 'active', 'order')
    list_filter = ('agency', 'product_type', 'active')
    search_fields = ('name', 'supplier__name')
    inlines = [RatePeriodInline]


@admin.register(RateGroup)
class RateGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'supplier', 'agency', 'order')
    list_filter = ('agency',)


@admin.register(RateItem)
class RateItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'agency', 'status', 'pricing_type', 'tax', 'commission', 'markup')
    list_filter = ('agency', 'status', 'pricing_type')
    search_fields = ('name',)


@admin.register(RatePeriod)
class RatePeriodAdmin(admin.ModelAdmin):
    list_display = ('product', 'rate_group', 'date_from', 'date_to', 'created_at')
    list_filter = ('agency',)
    search_fields = ('product__name',)
    inlines = [RateLineInline]


@admin.register(RateLine)
class RateLineAdmin(admin.ModelAdmin):
    list_display = ('rate_item', 'rate_period', 'bases', 'cost', 'rack')
    list_filter = ('rate_period__agency',)


class ItineraryDayInline(admin.StackedInline):
    model = ItineraryDay
    extra = 0
    show_change_link = True
    fields = ('day_number', 'destination', 'title', 'description')


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('name', 'agency', 'reference_date', 'duration_days', 'status', 'base_price', 'final_price', 'created_at')
    list_filter = ('agency', 'status')
    search_fields = ('name',)
    filter_horizontal = ('destinations',)
    inlines = [ItineraryDayInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {'fields': ('agency', 'name', 'description', 'cover_image', 'destinations')}),
        ('Scheduling', {'fields': ('reference_date', 'duration_days', 'status')}),
        ('Pricing', {'fields': ('base_price', 'final_price')}),
        ('Meta', {'fields': ('created_by', 'created_at', 'updated_at')}),
    )


class ItineraryItemInline(admin.TabularInline):
    model = ItineraryItem
    extra = 0
    fields = ('order', 'name', 'product_type', 'product', 'rate_period', 'fcu', 'included', 'cost_override', 'price_override')


@admin.register(ItineraryDay)
class ItineraryDayAdmin(admin.ModelAdmin):
    list_display = ('trip', 'day_number', 'destination', 'title')
    list_filter = ('trip__agency', 'trip')
    search_fields = ('trip__name', 'title')
    inlines = [ItineraryItemInline]
