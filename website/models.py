from django.db import models
from django.core.validators import MinValueValidator, FileExtensionValidator
from django.core.exceptions import ValidationError

def validate_banner_size(value):
    if value.size > 50 * 1024 * 1024:
        raise ValidationError("Video must be 50 MB or smaller. Compress the MP4 before uploading.")

image_validator = [FileExtensionValidator(["jpg", "jpeg", "png", "webp", "svg"]) ]

class SiteSettings(models.Model):
    brand_logo = models.FileField(upload_to='branding/', blank=True)
    brand_symbol = models.FileField(upload_to='branding/', blank=True)
    brand_favicon = models.FileField(upload_to='branding/', blank=True)
    company_logo = models.FileField(upload_to='branding/', blank=True)
    social_share_image = models.FileField(upload_to='branding/', blank=True)
    analytics_enabled = models.BooleanField(default=False, help_text='Anonymous aggregate counts only. No visitor IDs, IP addresses or cookies used for analytics.')
    search_verification = models.CharField(max_length=200, blank=True, help_text='Google Search Console verification token only, not HTML.')
    hero_video = models.FileField(upload_to="hero_banners/", blank=True, validators=[FileExtensionValidator(["mp4"]), validate_banner_size], help_text="Optional MP4 (max 50 MB). Leave empty to use the bundled banner.")
    hero_video_enabled = models.BooleanField(default=True, help_text="Show the homepage video banner.")
    hero_background_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional homepage hero background image.")
    hero_card_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional image inside the hero highlight card.")
    network_left_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional left access point image for the connectivity card.")
    network_core_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional server or controller image for the connectivity card.")
    network_right_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional right access point image for the connectivity card.")
    story_image_one = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional first photo story image.")
    story_image_two = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional second photo story image.")
    story_image_three = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional third photo story image.")
    hardware_showcase_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional hardware showcase image.")
    final_cta_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional image for the large final call to action section.")
    about_image = models.FileField(upload_to="about_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="Optional About page photograph.")
    about_building_image = models.FileField(upload_to="about_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="About page building / location image.")
    about_space_image = models.FileField(upload_to="about_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="About page connected space image.")
    how_site_image = models.FileField(upload_to="how_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="How it works: site planning image.")
    how_customer_image = models.FileField(upload_to="how_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="How it works: customer experience image.")
    company_background_image = models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Company profile background photo.')
    payment_hero_image = models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Payments page customer phone photo.')
    payment_business_image = models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Payments page business setting photo.')
    platform_image = models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Platform overview business photo.')
    contact_image = models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Contact page planning photo.')
    platform_screenshot = models.FileField(upload_to="editorial_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text='Optional real platform screenshot; remove private customer data before upload.')
    footer_background_image = models.FileField(upload_to="home_media/", blank=True, validators=image_validator, help_text="Optional footer background image.")
    title_en = models.CharField(max_length=100, blank=True)
    title_sw = models.CharField(max_length=100, blank=True)
    description_en = models.TextField(blank=True)
    description_sw = models.TextField(blank=True)
    announcement_en = models.CharField(max_length=160, blank=True)
    announcement_sw = models.CharField(max_length=160, blank=True)
    register_url = models.URLField(blank=True)
    login_url = models.URLField(blank=True)
    email = models.EmailField(blank=True)
    whatsapp = models.CharField(max_length=20, blank=True, help_text='International digits only, e.g. 255...')
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    x_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)
    shop_url = models.URLField(blank=True, help_text='Optional shop URL, for example https://worldlinksecurity.co.tz/shop')
    def __str__(self): return 'Website configuration'
    class Meta:
        verbose_name_plural = 'Site settings'

class FAQ(models.Model):
    question_en = models.CharField(max_length=180)
    question_sw = models.CharField(max_length=180, blank=True)
    answer_en = models.TextField()
    answer_sw = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    class Meta: ordering = ['order','pk']
    def __str__(self): return self.question_en

class Plan(models.Model):
    name = models.CharField(max_length=70)
    description_en = models.CharField(max_length=220)
    description_sw = models.CharField(max_length=220, blank=True)
    price_tzs = models.PositiveIntegerField(null=True, blank=True, validators=[MinValueValidator(1)], help_text='Leave blank for contact pricing.')
    features_en = models.TextField(help_text='One item per line')
    features_sw = models.TextField(blank=True, help_text='One item per line')
    featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    class Meta: ordering=['order','pk']
    def __str__(self): return self.name

class Article(models.Model):
    cover_image = models.FileField(upload_to="article_media/", blank=True)
    title_en = models.CharField(max_length=160)
    title_sw = models.CharField(max_length=160, blank=True)
    slug = models.SlugField(unique=True, max_length=160)
    summary_en = models.CharField(max_length=250)
    summary_sw = models.CharField(max_length=250, blank=True)
    body_en = models.TextField()
    body_sw = models.TextField(blank=True)
    category = models.CharField(max_length=60, default='Guide')
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering=['-published_at']
    def __str__(self): return self.title_en

class Hardware(models.Model):
    image = models.FileField(upload_to="hardware_media/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])], help_text="Upload a photograph of this exact device.")
    name = models.CharField(max_length=120)
    description_en = models.TextField()
    description_sw = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[('tested','Tested device'),('check','Requires verification')], default='check')
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    class Meta: ordering=['order','pk']
    def __str__(self): return self.name

class Inquiry(models.Model):
    TOPICS=[('demo','Product demonstration'),('setup','Hotspot setup'),('pricing','Pricing'),('support','Support'),('other','Other')]
    name=models.CharField(max_length=100)
    email=models.EmailField(blank=True)
    phone=models.CharField(max_length=32,blank=True)
    topic=models.CharField(max_length=20,choices=TOPICS)
    message=models.TextField(max_length=3000)
    consent=models.BooleanField(default=False)
    status=models.CharField(max_length=20,choices=[('new','New'),('working','In progress'),('closed','Closed')],default='new')
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['-created_at']
        verbose_name_plural='Inquiries'
    def __str__(self): return f'{self.name} — {self.get_topic_display()}'


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    consent_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    language = models.CharField(max_length=2, choices=[('en','English'),('sw','Kiswahili')], default='en')
    class Meta:
        ordering = ['-consent_at']
    def __str__(self): return self.email


class ContentText(models.Model):
    key = models.CharField(max_length=64, unique=True, editable=False)
    source_en = models.TextField()
    text_en = models.TextField(blank=True, help_text='Leave blank to retain original English copy.')
    text_sw = models.TextField(blank=True, help_text='Leave blank to retain original Kiswahili copy.')
    source_sw = models.TextField(blank=True)
    class Meta:
        verbose_name = 'Website text'
        verbose_name_plural = 'Website text library'
        ordering = ['source_en']
    def __str__(self): return self.source_en[:100]

class DetailMedia(models.Model):
    slug = models.SlugField(unique=True, max_length=80)
    image = models.FileField(upload_to='detail_media/', blank=True)
    alt_en = models.CharField(max_length=180, blank=True)
    alt_sw = models.CharField(max_length=180, blank=True)
    def __str__(self): return self.slug

class PageSEO(models.Model):
    path = models.CharField(max_length=240, unique=True, help_text='Local page path, e.g. /payments/ (no query string).')
    title_en = models.CharField(max_length=100, blank=True)
    title_sw = models.CharField(max_length=100, blank=True)
    description_en = models.CharField(max_length=250, blank=True)
    description_sw = models.CharField(max_length=250, blank=True)
    share_image = models.FileField(upload_to='seo_media/', blank=True)
    def clean(self):
        if not self.path.startswith('/') or self.path.startswith('//') or not self.path.endswith('/') or any(c in self.path for c in '?#\\'):
            raise ValidationError({'path': 'Enter a local path beginning and ending with /.'})
    def __str__(self): return self.path

class DailyMetric(models.Model):
    day = models.DateField()
    event = models.CharField(max_length=20, choices=[('view','Page views'),('register','Registration clicks'),('whatsapp','WhatsApp clicks'),('store','Store clicks')])
    page = models.CharField(max_length=80)
    count = models.PositiveBigIntegerField(default=0)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['day','event','page'], name='unique_website_daily_metric')]
        ordering = ['-day','page','event']
    def __str__(self): return f'{self.day} {self.page} {self.event}'

class InquiryEmail(models.Model):
    inquiry = models.ForeignKey(Inquiry, on_delete=models.CASCADE, related_name='notifications')
    kind = models.CharField(max_length=12, choices=[('staff','Staff alert'),('customer','Customer confirmation')])
    recipient = models.EmailField()
    language = models.CharField(max_length=2, default='en')
    status = models.CharField(max_length=12, choices=[('pending','Pending'),('sending','Sending'),('sent','Sent'),('failed','Failed')], default='pending')
    attempts = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    last_error = models.CharField(max_length=180, blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['inquiry','kind','recipient'], name='unique_inquiry_email_recipient')]
        ordering = ['-pk']
    def __str__(self): return f'Inquiry {self.inquiry_id} / {self.kind} / {self.status}'


class WebsiteNotification(models.Model):
    event_key = models.CharField(max_length=80)
    inquiry = models.ForeignKey(Inquiry, null=True, blank=True, on_delete=models.CASCADE, related_name='website_notices')
    subscriber = models.ForeignKey(NewsletterSubscriber, null=True, blank=True, on_delete=models.CASCADE, related_name='website_notices')
    kind = models.CharField(max_length=24, choices=[('customer_sms','Customer SMS'),('staff_sms','Staff SMS'),('newsletter','Newsletter confirmation')])
    channel = models.CharField(max_length=8, choices=[('sms','SMS'),('email','Email')])
    recipient = models.CharField(max_length=254)
    language = models.CharField(max_length=2, default='en')
    subject = models.CharField(max_length=180, blank=True)
    body = models.TextField()
    status = models.CharField(max_length=12, choices=[('pending','Pending'),('sending','Sending'),('sent','Accepted by provider'),('failed','Failed'),('review','Needs review'),('cancelled','Cancelled')], default='pending')
    attempts = models.PositiveIntegerField(default=0)
    last_error = models.CharField(max_length=180, blank=True)
    provider_ref = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-pk']
        constraints = [models.UniqueConstraint(fields=['event_key','channel','recipient'], name='unique_website_notice_recipient')]
    def __str__(self):
        return f'{self.event_key} / {self.kind} / {self.status}'


class SmsDailyBudget(models.Model):
    day = models.DateField(unique=True)
    attempts = models.PositiveIntegerField(default=0)
    def __str__(self):
        return f'{self.day}: {self.attempts}'
