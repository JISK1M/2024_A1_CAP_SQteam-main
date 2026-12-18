from django.db import models

class event_board(models.Model):
    id = models.IntegerField(primary_key=True, unique=True)
    time = models.DateTimeField(blank=True, null=True)
    where = models.CharField(max_length=50, blank=True, null=True)
    event = models.CharField(max_length=50, blank=True, null=True)
    path = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'event'

class notice_board(models.Model):
    title = models.CharField(primary_key=True, max_length=45)
    content = models.CharField(max_length=100, blank=True, null=True)
    time = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'notice'
        db_table_comment = '공지사항'