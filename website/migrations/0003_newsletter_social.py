from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('website','0002_seed_content')]
    operations = [
        migrations.AddField(model_name='sitesettings',name='facebook_url',field=models.URLField(blank=True)),
        migrations.AddField(model_name='sitesettings',name='instagram_url',field=models.URLField(blank=True)),
        migrations.AddField(model_name='sitesettings',name='x_url',field=models.URLField(blank=True)),
        migrations.AddField(model_name='sitesettings',name='linkedin_url',field=models.URLField(blank=True)),
        migrations.AddField(model_name='sitesettings',name='youtube_url',field=models.URLField(blank=True)),
        migrations.AddField(model_name='sitesettings',name='tiktok_url',field=models.URLField(blank=True)),
        migrations.CreateModel(name='NewsletterSubscriber', fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('email',models.EmailField(max_length=254,unique=True)),
            ('consent_at',models.DateTimeField(auto_now_add=True)),
            ('is_active',models.BooleanField(default=True)),
            ('language',models.CharField(choices=[('en','English'),('sw','Kiswahili')],default='en',max_length=2)),
        ], options={'ordering':['-consent_at']}),
    ]
