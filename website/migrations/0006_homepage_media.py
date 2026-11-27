from django.db import migrations, models
import website.models
from django.core.validators import FileExtensionValidator


class Migration(migrations.Migration):
    dependencies = [
        ('website', '0005_hero_video'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitesettings',
            name='footer_background_image',
            field=models.FileField(blank=True, help_text='Optional footer background image.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='final_cta_image',
            field=models.FileField(blank=True, help_text='Optional image for the large final call to action section.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='hardware_showcase_image',
            field=models.FileField(blank=True, help_text='Optional hardware showcase image.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='hero_background_image',
            field=models.FileField(blank=True, help_text='Optional homepage hero background image.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='hero_card_image',
            field=models.FileField(blank=True, help_text='Optional image inside the hero highlight card.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='network_core_image',
            field=models.FileField(blank=True, help_text='Optional server or controller image for the connectivity card.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='network_left_image',
            field=models.FileField(blank=True, help_text='Optional left access point image for the connectivity card.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='network_right_image',
            field=models.FileField(blank=True, help_text='Optional right access point image for the connectivity card.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='shop_url',
            field=models.URLField(blank=True, help_text='Optional shop URL, for example https://worldlinksecurity.co.tz/shop'),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='story_image_one',
            field=models.FileField(blank=True, help_text='Optional first photo story image.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='story_image_three',
            field=models.FileField(blank=True, help_text='Optional third photo story image.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
        migrations.AddField(
            model_name='sitesettings',
            name='story_image_two',
            field=models.FileField(blank=True, help_text='Optional second photo story image.', upload_to='home_media/', validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]),
        ),
    ]
