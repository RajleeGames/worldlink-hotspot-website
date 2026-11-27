from django.db import migrations


def seed_pricing(apps, schema_editor):
    Plan = apps.get_model('website', 'Plan')
    Plan.objects.get_or_create(
        name='Business Starter',
        defaults={
            'description_en': 'Monthly cloud access for a growing Wi-Fi business.',
            'description_sw': 'Ufikiaji wa mwezi wa mfumo wa wingu kwa biashara ya Wi-Fi inayokua.',
            'price_tzs': 20000,
            'features_en': '\n'.join([
                'Cloud workspace access',
                'Voucher package management',
                'Connected users and session overview',
                'Sales and expense overview',
                'Mobile browser access',
                'WorldLink setup support',
            ]),
            'features_sw': '\n'.join([
                'Ufikiaji wa mfumo wa wingu',
                'Usimamizi wa vifurushi vya vocha',
                'Watumiaji waliounganishwa na muhtasari wa session',
                'Muhtasari wa mauzo na gharama',
                'Ufikiaji kwa simu',
                'Msaada wa usanidi kutoka WorldLink',
            ]),
            'featured': True,
            'order': 1,
            'is_published': True,
        },
    )


class Migration(migrations.Migration):
    dependencies = [('website', '0003_newsletter_social')]
    operations = [migrations.RunPython(seed_pricing, migrations.RunPython.noop)]
