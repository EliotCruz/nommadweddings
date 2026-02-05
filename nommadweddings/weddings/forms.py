from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML
from crispy_forms.layout import Column
from crispy_forms.layout import Layout
from crispy_forms.layout import Row
from django import forms

from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = [
           "content"
        ]


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "POST"

        self.helper.form_id = "comment_form"
        self.helper.layout = Layout(
            Row(
                Column("content", css_class="col-md-12"),
            ),
            Row(
                Column(
                    HTML(
                        '<button type="submit" id="modal_submit" class="btn btn-black"><i class="fas fa-save"></i> Guardar</button>',
                    ),
                    css_class="text-end col-7",
                ),
            ),

        )
