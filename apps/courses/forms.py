from django import forms
from .models import Review, VideoComment

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']

class CommentForm(forms.ModelForm):
    class Meta:
        model = VideoComment
        fields = ['text']
