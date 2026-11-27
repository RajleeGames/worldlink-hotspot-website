from django.db import migrations, models
import django.core.validators
import website.models

def update_pricing_faq(apps, schema_editor):
    FAQ = apps.get_model('website', 'FAQ')
    FAQ.objects.filter(question_en='How much does it cost?', answer_en='Contact us for current subscriptions, equipment and installation pricing.').update(answer_en='The Business Starter subscription is TZS 20,000 per month. Contact us for equipment, installation and any applicable payment fees.', answer_sw='Usajili wa Business Starter ni TZS 20,000 kwa mwezi. Wasiliana nasi kuhusu vifaa, usakinishaji na ada za malipo zinazoweza kutumika.')

class Migration(migrations.Migration):
    dependencies = [('website', '0004_seed_pricing')]
    operations = [
        migrations.AddField(model_name='sitesettings', name='hero_video', field=models.FileField(blank=True, upload_to='hero_banners/', validators=[django.core.validators.FileExtensionValidator(['mp4']), website.models.validate_banner_size], help_text='Optional MP4 (max 50 MB). Leave empty to use the bundled banner.')),
        migrations.AddField(model_name='sitesettings', name='hero_video_enabled', field=models.BooleanField(default=True, help_text='Show the homepage video banner.')),
        migrations.RunPython(update_pricing_faq, migrations.RunPython.noop),
    ]
