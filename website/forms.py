from django import forms
from .models import Inquiry
from .beem import normalize_phone
class InquiryForm(forms.ModelForm):
    company_website=forms.CharField(required=False,widget=forms.TextInput(attrs={'tabindex':'-1','autocomplete':'off'}))
    consent=forms.BooleanField(required=True)
    class Meta:
        model=Inquiry
        fields=['name','email','phone','topic','message','consent']
        widgets={'message':forms.Textarea(attrs={'rows':5}),'name':forms.TextInput(attrs={'autocomplete':'name'}),'email':forms.EmailInput(attrs={'autocomplete':'email'}),'phone':forms.TextInput(attrs={'autocomplete':'tel'})}
    def __init__(self,*args,lang='en',**kwargs):
        super().__init__(*args,**kwargs)
        self.lang=lang
        self.fields['email'].required=False
        self.fields['phone'].widget.attrs.update({'inputmode':'tel','placeholder':'0780 850 748'})
        self.fields['email'].label='Email (optional)'
        if lang=='sw':
            labels={'name':'Jina','email':'Barua pepe (si lazima)','phone':'Simu (si lazima)','topic':'Mada','message':'Ujumbe','consent':'Ninakubali taarifa zangu zitumike kujibu ombi langu, ikiwemo uthibitisho kwa barua pepe na SMS.'}
            self.fields['topic'].choices=[('demo','Onyesho la mfumo'),('setup','Usanidi wa hotspot'),('pricing','Bei'),('support','Msaada'),('other','Nyingine')]
            for key,label in labels.items(): self.fields[key].label=label
            for field in self.fields.values(): field.error_messages['required']='Sehemu hii inahitajika.'
        else:
            self.fields['phone'].label='Phone (optional)'
            self.fields['consent'].label='I agree to the use of my information to respond to this inquiry, including email and SMS confirmations.'
    def clean_company_website(self):
        if self.cleaned_data.get('company_website'): raise forms.ValidationError('Unable to submit this form.')
        return ''
    def clean_message(self):
        msg=self.cleaned_data['message'].strip()
        if len(msg)<10: raise forms.ValidationError('Please enter at least 10 characters.')
        return msg

    def clean_email(self):
        return self.cleaned_data.get('email','').strip().lower()
    def clean_phone(self):
        try:
            return normalize_phone(self.cleaned_data.get('phone',''))
        except ValueError:
            raise forms.ValidationError('Weka namba sahihi ya simu ya Tanzania.' if self.lang=='sw' else 'Enter a valid Tanzanian mobile number, e.g. 0780 850 748.')
    def clean(self):
        data=super().clean()
        if not data.get('email') and not data.get('phone') and not (self.errors.get('email') or self.errors.get('phone')):
            raise forms.ValidationError('Weka barua pepe au namba ya simu.' if self.lang=='sw' else 'Enter an email address or a mobile phone number.')
        return data
