from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Equipment, BorrowRecord


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'borrowing/register.html', {'form': form})


@login_required
def dashboard(request):
    if request.method == 'POST':
        equipment_id = request.POST.get('equipment_id')
        quantity = request.POST.get('quantity')
        return_date = request.POST.get('return_date')

        item = get_object_or_404(Equipment, id=equipment_id)
        try:
            qty = int(quantity)
        except (TypeError, ValueError):
            qty = 0

        if 0 < qty <= item.available_quantity and return_date:
            BorrowRecord.objects.create(
                borrower=request.user,
                equipment=item,
                quantity=qty,
                return_date=return_date,
                status='Pending'
            )
        return redirect('dashboard')

    equipment_list = Equipment.objects.all().order_by('name')
    my_records = BorrowRecord.objects.filter(borrower=request.user).order_by('-borrow_date', '-id')

    context = {
        'equipment_list': equipment_list,
        'equipments': equipment_list,
        'items': equipment_list,
        'my_records': my_records,
        'records': my_records,
        'total_items': equipment_list.count(),
        'available_items': sum(e.available_quantity for e in equipment_list),
        'active_loans': my_records.filter(status__in=['Pending', 'Approved']).count(),
    }
    return render(request, 'borrowing/dashboard.html', context)


# --- REST API ENDPOINTS FOR TKINTER DESKTOP ADMIN CONSOLE ---

def api_inventory(request):
    items = Equipment.objects.all().order_by('id')
    data = [
        {
            'id': item.id,
            'name': item.name,
            'category': item.category,
            'total_quantity': item.total_quantity,
            'available_quantity': item.available_quantity,
            'condition': item.condition,
        }
        for item in items
    ]
    return JsonResponse({'inventory': data})


@csrf_exempt
def api_add_inventory(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            qty = int(data.get('total_quantity', 1))
            item = Equipment.objects.create(
                name=data.get('name', '').strip(),
                category=data.get('category', 'General').strip(),
                total_quantity=qty,
                available_quantity=qty,
                condition=data.get('condition', 'Good').strip()
            )
            return JsonResponse({'status': 'success', 'id': item.id})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'POST required'}, status=405)

@csrf_exempt
def api_delete_inventory(request, item_id):
    if request.method in ['POST', 'DELETE']:
        item = get_object_or_404(Equipment, id=item_id)
        item.delete()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error', 'message': 'POST or DELETE required'}, status=405)

def api_requests(request):
    records = BorrowRecord.objects.select_related('borrower', 'equipment').all().order_by('-id')
    data = [
        {
            'id': r.id,
            'borrower': r.borrower.username,
            'equipment': r.equipment.name,
            'quantity': r.quantity,
            'borrow_date': str(r.borrow_date),
            'return_date': str(r.return_date),
            'status': r.status,
        }
        for r in records
    ]
    return JsonResponse({'requests': data})


@csrf_exempt
def api_update_status(request, record_id):
    if request.method == 'POST':
        record = get_object_or_404(BorrowRecord, id=record_id)
        data = json.loads(request.body)
        action = data.get('status')
        item = record.equipment

        if action == 'Approved' and record.status == 'Pending':
            if item.available_quantity >= record.quantity:
                item.available_quantity -= record.quantity
                item.save()
                record.status = 'Approved'
                record.save()
            else:
                return JsonResponse({'status': 'error', 'message': 'Insufficient stock'}, status=400)

        elif action == 'Rejected' and record.status == 'Pending':
            record.status = 'Rejected'
            record.save()

        elif action == 'Returned' and record.status == 'Approved':
            item.available_quantity += record.quantity
            item.save()
            record.status = 'Returned'
            record.save()

        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error', 'message': 'POST required'}, status=405)