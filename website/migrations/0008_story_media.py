from django.db import migrations, models
from django.core.validators import FileExtensionValidator


class Migration(migrations.Migration):
    dependencies = [('website', '0007_catalogue_media')]
    operations = [
        migrations.AddField(model_name="sitesettings", name="about_building_image", field=models.FileField(blank=True, upload_to="about_media/", validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="About page building / location image.")),
        migrations.AddField(model_name="sitesettings", name="about_space_image", field=models.FileField(blank=True, upload_to="about_media/", validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="About page connected space image.")),
        migrations.AddField(model_name="sitesettings", name="how_site_image", field=models.FileField(blank=True, upload_to="how_media/", validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="How it works: site planning image.")),
        migrations.AddField(model_name="sitesettings", name="how_customer_image", field=models.FileField(blank=True, upload_to="how_media/", validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="How it works: customer experience image.")),
    ]
