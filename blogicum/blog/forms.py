from django.forms import BooleanField, DateTimeInput, ModelForm
from django.utils import timezone

from .models import Comment, Post


class PostForm(ModelForm):
    schedule_publication = BooleanField(
        label='Запланировать публикацию', required=False,
    )

    class Meta:
        model = Post
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image')
        widgets = {
            'pub_date': DateTimeInput(
                format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'},
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        date_field = self.fields['pub_date']
        date_field.required = False
        timezone_name = timezone.get_current_timezone_name()
        date_field.help_text = f'Время в часовом поясе {timezone_name}.'
        pub_date = self.instance.pub_date
        if pub_date and pub_date > timezone.now():
            self.initial['schedule_publication'] = True
        else:
            self.initial['pub_date'] = ''

    def clean(self):
        cleaned_data = super().clean()
        if 'pub_date' not in cleaned_data:
            return cleaned_data

        now = timezone.now()
        pub_date = cleaned_data['pub_date']
        if cleaned_data['schedule_publication']:
            if not pub_date or pub_date <= now:
                self.add_error('pub_date', 'Выберите дату и время в будущем.')
        elif (
            self.add_prefix('schedule_publication') in self.data
            or not pub_date
        ):
            previous_date = self.instance.pub_date
            cleaned_data['pub_date'] = (
                previous_date if previous_date and previous_date <= now
                else now
            )
        return cleaned_data


class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
