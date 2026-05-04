from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('login/', views.agency_login, name='login'),
    path('logout/', views.agency_logout, name='logout'),
    path('', views.agency_dashboard, name='agency_dashboard'),
    path('trips/', views.trip_list, name='trip_list'),
    path('trips/<int:pk>/', views.trip_detail, name='trip_detail'),

    # Users
    path('users/', views.user_list, name='user_list'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),

    # Products – Destinations
    path('products/destinations/', views.destination_list, name='destination_list'),
    path('products/destinations/create/', views.destination_create, name='destination_create'),
    path('products/destinations/<int:dest_id>/edit/', views.destination_edit, name='destination_edit'),
    path('products/destinations/<int:dest_id>/delete/', views.destination_delete, name='destination_delete'),

    # Products – Products
    path('products/', views.product_list, name='product_list'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:product_id>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:product_id>/delete/', views.product_delete, name='product_delete'),

    # Finance – Clients
    path('finance/suppliers/', views.supplier_list, name='supplier_list'),
    path('finance/suppliers/create/', views.supplier_create, name='supplier_create'),
    path('finance/suppliers/<int:supplier_id>/edit/', views.supplier_edit, name='supplier_edit'),
    path('finance/suppliers/<int:supplier_id>/delete/', views.supplier_delete, name='supplier_delete'),

    path('finance/clients/', views.client_list, name='client_list'),
    path('finance/clients/create/', views.client_create, name='client_create'),
    path('finance/clients/<int:client_id>/edit/', views.client_edit, name='client_edit'),
    path('finance/clients/<int:client_id>/delete/', views.client_delete, name='client_delete'),

    # Settings
    path('settings/profile/', views.agency_profile, name='agency_profile'),

    # Preferences
    path('settings/preferences/', views.preferences, name='preferences'),
    path('settings/departments/create/', views.department_create, name='department_create'),
    path('settings/departments/<int:dept_id>/edit/', views.department_edit, name='department_edit'),
    path('settings/departments/<int:dept_id>/delete/', views.department_delete, name='department_delete'),
    path('settings/categories/create/', views.category_create, name='category_create'),
    path('settings/categories/<int:cat_id>/edit/', views.category_edit, name='category_edit'),
    path('settings/categories/<int:cat_id>/delete/', views.category_delete, name='category_delete'),
    path('settings/client-fields/create/', views.client_field_create, name='client_field_create'),
    path('settings/client-fields/<int:field_id>/edit/', views.client_field_edit, name='client_field_edit'),
    path('settings/client-fields/<int:field_id>/delete/', views.client_field_delete, name='client_field_delete'),
    path('settings/supplier-fields/create/', views.supplier_field_create, name='supplier_field_create'),
    path('settings/supplier-fields/<int:field_id>/edit/', views.supplier_field_edit, name='supplier_field_edit'),
    path('settings/supplier-fields/<int:field_id>/delete/', views.supplier_field_delete, name='supplier_field_delete'),

    path('settings/product-fields/create/', views.product_field_create, name='product_field_create'),
    path('settings/product-fields/<int:field_id>/edit/', views.product_field_edit, name='product_field_edit'),
    path('settings/product-fields/<int:field_id>/delete/', views.product_field_delete, name='product_field_delete'),

    # Rates
    path('rates/', views.rate_list, name='rate_list'),
    path('rates/period/new/', views.rate_period_create, name='rate_period_create'),
    path('rates/period/<int:period_id>/edit/', views.rate_period_edit, name='rate_period_edit'),
    path('rates/period/<int:period_id>/delete/', views.rate_period_delete, name='rate_period_delete'),
    path('rates/line/<int:period_id>/new/', views.rate_line_create, name='rate_line_create'),
    path('rates/line/<int:line_id>/delete/', views.rate_line_delete, name='rate_line_delete'),
    path('rates/items/search/', views.rate_item_search, name='rate_item_search'),

]
