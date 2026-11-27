from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('website', '0011_launch_guides')]
    operations = [
        migrations.AlterField(model_name='inquiry', name='email', field=models.EmailField(blank=True, max_length=254)),
        migrations.RemoveConstraint(model_name='inquiryemail', name='unique_inquiry_email_kind'),
        migrations.AddConstraint(model_name='inquiryemail', constraint=models.UniqueConstraint(fields=('inquiry','kind','recipient'), name='unique_inquiry_email_recipient')),
        migrations.CreateModel(name='WebsiteNotification', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('event_key', models.CharField(max_length=80)),
            ('kind', models.CharField(max_length=24, choices=[('customer_sms','Customer SMS'),('staff_sms','Staff SMS'),('newsletter','Newsletter confirmation')])),
            ('channel', models.CharField(max_length=8, choices=[('sms','SMS'),('email','Email')])),
            ('recipient', models.CharField(max_length=254)),
            ('language', models.CharField(max_length=2, default='en')),
            ('subject', models.CharField(max_length=180, blank=True)),
            ('body', models.TextField()),
            ('status', models.CharField(max_length=12, choices=[('pending','Pending'),('sending','Sending'),('sent','Accepted by provider'),('failed','Failed'),('review','Needs review'),('cancelled','Cancelled')], default='pending')),
            ('attempts', models.PositiveIntegerField(default=0)),
            ('last_error', models.CharField(max_length=180, blank=True)),
            ('provider_ref', models.CharField(max_length=120, blank=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('updated_at', models.DateTimeField(auto_now=True)),
            ('inquiry', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='website_notices', to='website.inquiry')),
            ('subscriber', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='website_notices', to='website.newslettersubscriber')),
        ], options={'ordering':['-pk'], 'constraints':[models.UniqueConstraint(fields=('event_key','channel','recipient'), name='unique_website_notice_recipient')]}),
        migrations.CreateModel(name='SmsDailyBudget', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('day', models.DateField(unique=True)),
            ('attempts', models.PositiveIntegerField(default=0)),
        ]),
    ]
