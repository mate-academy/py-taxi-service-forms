from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from taxi.models import Car, Manufacturer


class CarForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.add_input(Submit("submit", "Submit"))

    class Meta:
        model = Car
        fields = "__all__"
        widgets = {"drivers": forms.CheckboxSelectMultiple(), }


class ManufacturerForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.add_input(Submit("submit", "Submit"))

    class Meta:
        model = Manufacturer
        fields = "__all__"
