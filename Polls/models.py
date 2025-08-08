from django.db import models
from django.utils import timezone

class Poll(models.Model):
    question = models.CharField(max_length=200)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.question

    def get_total_votes(self):
        return sum(choice.votes for choice in self.choices.all())

class Choice(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=100)
    votes = models.IntegerField(default=0)

    def __str__(self):
        return self.text

    def get_vote_percentage(self):
        total_votes = self.poll.get_total_votes()
        if total_votes == 0:
            return 0
        return round((self.votes / total_votes) * 100, 1)

class Vote(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    session_key = models.CharField(max_length=40)
    voted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ['poll', 'session_key']
