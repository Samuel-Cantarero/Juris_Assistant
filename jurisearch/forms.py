from django import forms

class SearchForm(forms.Form):
    palabras_clave = forms.CharField(label='Palabras clave', required=False)