from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    USER_TYPES=(
        ('borrower','Borrower'),
        ('lender','Lender')
    )

    phone=models.CharField(max_length=20)
    address=models.TextField()
    user_type=models.CharField(max_length=20,choices=USER_TYPES)

    def __str__(self):
        return self.username


# lender module


class Item(models.Model):

    CONDITION_CHOICES = (
        ('new', 'New'),
        ('good', 'Good'),
        ('used', 'Used'),
    )

    lender = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=100)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES)
    image = models.ImageField(upload_to='item_images')
    is_available = models.BooleanField(default=True)
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return self.name



# borrow request

class BorrowRequest(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
        ('returned', 'Returned')
    )

    borrower = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    request_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.item and self.start_date and self.end_date:
            days = (self.end_date - self.start_date).days
            self.total_amount = self.item.price_per_day * days

        super().save(*args, **kwargs)

    def __str__(self):
        return self.item.name






#  payment module



class Payment(models.Model):

    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    )

    borrow_request = models.ForeignKey(
        BorrowRequest,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(max_digits=10, decimal_places=2)

   

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.borrow_request.id)
