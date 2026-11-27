from django.db import migrations, models
from django.core.validators import FileExtensionValidator

class Migration(migrations.Migration):
    dependencies = [("website", "0008_story_media")]
    operations = [
        migrations.AddField(model_name="sitesettings", name="company_background_image", field=models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Company profile background photo.')),
        migrations.AddField(model_name="sitesettings", name="payment_hero_image", field=models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Payments page customer phone photo.')),
        migrations.AddField(model_name="sitesettings", name="payment_business_image", field=models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Payments page business setting photo.')),
        migrations.AddField(model_name="sitesettings", name="platform_image", field=models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Platform overview business photo.')),
        migrations.AddField(model_name="sitesettings", name="contact_image", field=models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Contact page planning photo.')),
        migrations.AddField(model_name="sitesettings", name="platform_screenshot", field=models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Optional real platform screenshot; remove private customer data before upload.')),
    ]
