from news.models import models
from news.models import User, Category


class Appointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name_of_post = models.CharField(max_length=255)
    text_of_post = models.TextField()

    def __str__(self):
        return (f'Здравствуйте {self.user.username}. '
                f'В категории {self.category.name} '
                f'опубликована свежая новость: {self.name_of_post}:{self.text_of_post}.')