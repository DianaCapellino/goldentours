from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0013_supplier_accommodation_type'),
    ]

    operations = [
        # 1. Rename the Service model to Product
        migrations.RenameModel(
            old_name='Service',
            new_name='Product',
        ),

        # 2. Rename service_type -> product_type on Product
        migrations.RenameField(
            model_name='product',
            old_name='service_type',
            new_name='product_type',
        ),

        # 3. Remove min_nights and max_nights from Product
        migrations.RemoveField(
            model_name='product',
            name='min_nights',
        ),
        migrations.RemoveField(
            model_name='product',
            name='max_nights',
        ),

        # 4. Change tour_timing from CharField with choices to plain TextField
        migrations.AlterField(
            model_name='product',
            name='tour_timing',
            field=models.TextField(blank=True, default=''),
        ),

        # 5. Update choices constant reference on product_type
        migrations.AlterField(
            model_name='product',
            name='product_type',
            field=models.CharField(
                choices=[
                    ('HOTEL', 'Hotel'),
                    ('TOUR', 'Tour'),
                    ('EXPERIENCE', 'Experience'),
                    ('TRANSFER', 'Transfer'),
                    ('PACKAGE', 'Package'),
                    ('INFORMATION', 'Information'),
                    ('ITEM', 'Item'),
                ],
                max_length=16,
            ),
        ),

        # 6. Rename RatePeriod.service -> RatePeriod.product
        migrations.RenameField(
            model_name='rateperiod',
            old_name='service',
            new_name='product',
        ),

        # 7. Rename ItineraryItem.service -> ItineraryItem.product
        migrations.RenameField(
            model_name='itineraryitem',
            old_name='service',
            new_name='product',
        ),

        # 8. Rename ItineraryItem.service_type -> ItineraryItem.product_type
        migrations.RenameField(
            model_name='itineraryitem',
            old_name='service_type',
            new_name='product_type',
        ),

        # 9. Update choices on ItineraryItem.product_type
        migrations.AlterField(
            model_name='itineraryitem',
            name='product_type',
            field=models.CharField(
                choices=[
                    ('HOTEL', 'Hotel'),
                    ('TOUR', 'Tour'),
                    ('EXPERIENCE', 'Experience'),
                    ('TRANSFER', 'Transfer'),
                    ('PACKAGE', 'Package'),
                    ('INFORMATION', 'Information'),
                    ('ITEM', 'Item'),
                ],
                max_length=16,
            ),
        ),
    ]
