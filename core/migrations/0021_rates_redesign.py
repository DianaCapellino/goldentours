import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0020_productfielddef_applies_to'),
    ]

    operations = [
        # Clear old rate period data (schema is incompatible with new design)
        migrations.RunSQL('DELETE FROM core_rateperiod'),

        # ── RateGroup ──────────────────────────────────────────────────────
        migrations.CreateModel(
            name='RateGroup',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=120)),
                ('order', models.PositiveSmallIntegerField(default=0)),
                ('agency', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='rate_groups', to='core.agency')),
                ('supplier', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='rate_groups', to='core.supplier')),
            ],
            options={'ordering': ['order', 'name']},
        ),

        # ── RateItem ───────────────────────────────────────────────────────
        migrations.CreateModel(
            name='RateItem',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=120)),
                ('tax', models.DecimalField(decimal_places=2, default=0, max_digits=6)),
                ('commission', models.DecimalField(decimal_places=2, default=0, max_digits=6)),
                ('markup', models.DecimalField(decimal_places=2, default=0, max_digits=6)),
                ('status', models.CharField(
                    choices=[('ACTIVE','Active'),('INACTIVE','Inactive'),('DRAFT','Draft')],
                    default='ACTIVE', max_length=10)),
                ('pricing_type', models.CharField(
                    choices=[('PAX','Per passenger'),('GROUP','Per group')],
                    default='PAX', max_length=5)),
                ('note', models.TextField(blank=True)),
                ('agency', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='rate_items', to='core.agency')),
            ],
            options={'ordering': ['name']},
        ),

        # ── RatePeriod: add new fields (nullable so existing rows survive) ─
        migrations.AddField('rateperiod', 'agency',
            models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE,
                related_name='rate_periods', to='core.agency')),
        migrations.AddField('rateperiod', 'rate_group',
            models.ForeignKey(blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='periods', to='core.rategroup')),
        migrations.AddField('rateperiod', 'note',
            models.TextField(blank=True, default='')),
        migrations.AddField('rateperiod', 'created_at',
            models.DateTimeField(default=django.utils.timezone.now)),

        # ── RatePeriod: remove old fields ─────────────────────────────────
        migrations.RemoveField('rateperiod', 'season'),
        migrations.RemoveField('rateperiod', 'cost'),
        migrations.RemoveField('rateperiod', 'sell_price'),
        migrations.RemoveField('rateperiod', 'fcu'),
        migrations.RemoveField('rateperiod', 'variant'),
        migrations.RemoveField('rateperiod', 'active'),

        # ── RatePeriod: make agency non-nullable + update ordering ─────────
        migrations.AlterField('rateperiod', 'agency',
            models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                related_name='rate_periods', to='core.agency')),
        migrations.AlterModelOptions('rateperiod', {'ordering': ['-created_at']}),

        # ── RateLine ───────────────────────────────────────────────────────
        migrations.CreateModel(
            name='RateLine',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False)),
                ('bases', models.TextField(blank=True)),
                ('cost', models.DecimalField(decimal_places=2, max_digits=10)),
                ('rack', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('rate_item', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                    related_name='rate_lines', to='core.rateitem')),
                ('rate_period', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                    related_name='lines', to='core.rateperiod')),
            ],
        ),
    ]
