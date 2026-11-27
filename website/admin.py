from django.contrib import admin
from django import forms
from django.core.files.uploadedfile import UploadedFile
from django.db import models
from django.utils.html import format_html
from .media_tools import optimize_image
from .models import ContentText, DetailMedia, PageSEO, DailyMetric, InquiryEmail, WebsiteNotification, SmsDailyBudget

class ImageForm(forms.ModelForm):
    def clean(self):
        data = super().clean()
        for field, value in list(data.items()):
            if field == 'hero_video' and isinstance(value, UploadedFile):
                value.seek(0); header=value.read(16); value.seek(0)
                if len(header)<12 or header[4:8]!=b'ftyp': self.add_error(field, 'Upload a valid MP4 container.')
            elif isinstance(value, UploadedFile):
                try: data[field] = optimize_image(value, field)
                except forms.ValidationError as exc: self.add_error(field, exc)
        return data

class ImageWidget(forms.ClearableFileInput):
    def render(self, name, value, attrs=None, renderer=None):
        html = super().render(name, value, attrs, renderer)
        if value and getattr(value,'url',None) and name != 'hero_video':
            return format_html('<div><img src="{}" alt="Current image" style="max-width:220px;max-height:120px;object-fit:contain;margin-bottom:8px" loading="lazy"></div>{}',value.url,html)
        return html

class ImageAdmin(admin.ModelAdmin):
    form = ImageForm
    formfield_overrides = {models.FileField: {'widget': ImageWidget}}

from .models import SiteSettings, FAQ, Plan, Article, Hardware, Inquiry, NewsletterSubscriber


@admin.register(SiteSettings)
class SiteAdmin(ImageAdmin):
    fieldsets = (
        ("Branding and SEO", {"fields": ("brand_logo", "brand_symbol", "brand_favicon", "company_logo", "social_share_image", "search_verification", "analytics_enabled")}),
        ("Homepage video", {"fields": ("hero_video_enabled", "hero_video")}),
        ("Homepage images", {"fields": (
            "hero_background_image", "hero_card_image",
            "network_left_image", "network_core_image", "network_right_image",
            "story_image_one", "story_image_two", "story_image_three",
            "hardware_showcase_image", "final_cta_image", "footer_background_image",
        )}),
        ("About page", {"fields": ("about_image", "about_building_image", "about_space_image", "company_background_image")}),
        ("How it works page", {"fields": ("how_site_image", "how_customer_image")}),
        ("Payments page", {"fields": ("payment_hero_image", "payment_business_image")}),
        ("Platform overview", {"fields": ("platform_image", "platform_screenshot")}),
        ("Contact page", {"fields": ("contact_image",)}),
        ("Website content", {"fields": ("title_en", "title_sw", "description_en", "description_sw", "announcement_en", "announcement_sw")}),
        ("Portal and contact", {"fields": ("register_url", "login_url", "shop_url", "email", "whatsapp")}),
        ("Social profiles", {"fields": ("facebook_url", "instagram_url", "x_url", "linkedin_url", "youtube_url", "tiktok_url")}),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not SiteSettings.objects.exists()


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question_en', 'order', 'is_published')
    list_editable = ('order', 'is_published')
    search_fields = ('question_en', 'question_sw')


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_tzs', 'order', 'featured', 'is_published')
    list_editable = ('order', 'featured', 'is_published')


@admin.register(Article)
class ArticleAdmin(ImageAdmin):
    list_display = ('title_en', 'category', 'is_published', 'published_at')
    prepopulated_fields = {'slug': ('title_en',)}
    list_filter = ('is_published', 'category')
    search_fields = ('title_en', 'title_sw', 'body_en')


@admin.register(Hardware)
class HardwareAdmin(ImageAdmin):
    list_display = ('name', 'status', 'is_published', 'order')
    list_editable = ('status', 'is_published', 'order')
    search_fields = ('name', 'description_en', 'description_sw')


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'topic', 'email', 'status', 'created_at')
    list_filter = ('status', 'topic', 'created_at')
    search_fields = ('name', 'email', 'phone', 'message')
    list_editable = ('status',)
    readonly_fields = ('name', 'email', 'phone', 'topic', 'message', 'consent', 'created_at')

    def has_add_permission(self, request):
        return False


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'language', 'is_active', 'consent_at')
    list_filter = ('is_active', 'language')
    search_fields = ('email',)
    readonly_fields = ('consent_at',)

    def has_add_permission(self, request):
        return False


@admin.register(ContentText)
class TextAdmin(admin.ModelAdmin):
    list_display = ('source_en','has_override')
    search_fields = ('source_en','source_sw','text_en','text_sw')
    readonly_fields = ('source_en','source_sw')
    fields = ('source_en','text_en','source_sw','text_sw')
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
    @admin.display(boolean=True,description='Customized')
    def has_override(self,obj): return bool(obj.text_en or obj.text_sw)

@admin.register(DetailMedia)
class DetailMediaAdmin(ImageAdmin):
    list_display = ('slug','image')
    search_fields = ('slug',)
    readonly_fields = ('slug',)
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False

@admin.register(PageSEO)
class PageSEOAdmin(ImageAdmin):
    list_display = ('path','title_en','title_sw')
    search_fields = ('path','title_en','title_sw')

@admin.register(DailyMetric)
class DailyMetricAdmin(admin.ModelAdmin):
    list_display = ('day','page','event','count')
    list_filter = ('day','event')
    search_fields = ('page',)
    readonly_fields = ('day','page','event','count')
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False

@admin.register(InquiryEmail)
class InquiryEmailAdmin(admin.ModelAdmin):
    list_display = ('inquiry','kind','recipient','status','attempts','updated_at')
    list_filter = ('status','kind')
    readonly_fields = ('inquiry','kind','recipient','language','status','attempts','last_error','updated_at')
    actions = ('retry_failed',)
    def has_add_permission(self,request): return False
    @admin.action(description='Queue selected failed emails for retry')
    def retry_failed(self,request,queryset):
        count=queryset.filter(status='failed').update(status='pending',last_error='')
        self.message_user(request,f'{count} emails queued. Run send_inquiry_emails to deliver.')


@admin.register(WebsiteNotification)
class WebsiteNotificationAdmin(admin.ModelAdmin):
    list_display=('event_key','kind','recipient','status','attempts','updated_at')
    list_filter=('channel','kind','status','language')
    search_fields=('event_key','recipient','provider_ref')
    readonly_fields=('event_key','inquiry','subscriber','kind','channel','recipient','language','subject','body','status','attempts','last_error','provider_ref','created_at','updated_at')
    actions=('retry_failed',)
    def has_add_permission(self,request): return False
    @admin.action(description='Queue failed notifications for retry (not uncertain deliveries)')
    def retry_failed(self,request,queryset):
        count=queryset.filter(status='failed').update(status='pending',last_error='')
        self.message_user(request,f'{count} notifications queued. A running worker will process them.')

@admin.register(SmsDailyBudget)
class SmsDailyBudgetAdmin(admin.ModelAdmin):
    list_display=('day','attempts')
    readonly_fields=('day','attempts')
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False
