from django.db import migrations, models
from django.core.validators import FileExtensionValidator


def seed_devices(apps, schema_editor):
    Hardware = apps.get_model('website', 'Hardware')
    qs = Hardware.objects.using(schema_editor.connection.alias)
    candidates = [
        ('TP-Link Omada EAP110-Outdoor', 'eap110',
         'Entry-level outdoor 2.4 GHz access point. Confirm the hardware revision, controller compatibility and captive portal integration before deployment.',
         'Access point ya nje ya 2.4 GHz kwa kuanzia. Thibitisha toleo la kifaa, uoanifu wa controller na mfumo wa kuingia kabla ya usakinishaji.', 20),
        ('MikroTik hEX (RB750Gr3)', 'mikrotik',
         'Example wired RouterOS gateway with five Gigabit Ethernet ports. Pair with an access point for wireless coverage. Confirm routing and hotspot integration before purchase.',
         'Mfano wa router ya RouterOS yenye port tano za Gigabit Ethernet. Unganisha access point kwa huduma ya Wi-Fi. Thibitisha routing na ujumuishaji wa hotspot kabla ya kununua.', 30),
    ]
    for name, key, en, sw, order in candidates:
        if not qs.filter(name__icontains=key).exists():
            qs.create(name=name, description_en=en, description_sw=sw,
                      status='check', is_published=True, order=order)


class Migration(migrations.Migration):
    dependencies = [('website', '0006_homepage_media')]
    operations = [
        migrations.AddField(model_name='hardware', name='image', field=models.FileField(blank=True, upload_to='hardware_media/', validators=[FileExtensionValidator(['jpg','jpeg','png','webp'])], help_text='Upload a photograph of this exact device.')),
        migrations.AddField(model_name='sitesettings', name='about_image', field=models.FileField(blank=True, upload_to='about_media/', validators=[FileExtensionValidator(['jpg','jpeg','png','webp'])], help_text='Optional About page photograph.')),
        migrations.RunPython(seed_devices, migrations.RunPython.noop),
    ]
