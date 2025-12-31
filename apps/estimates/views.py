from django.views.generic import ListView, DetailView, View, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from apps.estimates.services import EstimateService
from apps.clients.services import ClientService
from apps.projects.services import ProjectService

class EstimateListView(LoginRequiredMixin, ListView):
    template_name = "estimates/estimate_list.html"
    context_object_name = "estimates"

    def get_queryset(self):
        return EstimateService.get_visible_estimates(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_create'] = self.request.user.has_perm('estimate.create')
        return context

class EstimateDetailView(LoginRequiredMixin, DetailView):
    template_name = "estimates/estimate_detail.html"
    context_object_name = "estimate"

    def get_object(self):
        return EstimateService.get_estimate(self.request.user, self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Flags
        context['can_update'] = self.request.user.has_perm('estimate.update')
        context['can_approve'] = self.request.user.has_perm('estimate.approve')
        context['can_convert'] = self.request.user.has_perm('estimate.convert_to_invoice')
        return context

class EstimateCreateView(LoginRequiredMixin, TemplateView):
    template_name = "estimates/estimate_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Load clients for dropdown
        context['clients'] = ClientService(self.request.user).get_visible_clients()
        # Load projects? Need client first.
        # For simplicity, load all visible projects (grouped by client in UI or just filter via JS/reloads)
        # MVP: Load all visible projects.
        context['projects'] = ProjectService(self.request.user).get_visible_projects() 
        return context

    def post(self, request, *args, **kwargs):
        from decimal import Decimal
        # Manual extraction to ensure service usage
        data = {
            'estimate_number': request.POST.get('estimate_number'),
            'project': request.POST.get('project'),
            'valid_until': request.POST.get('valid_until'),
            'tax_total': Decimal(request.POST.get('tax_total') or 0),
        }
        client_id = request.POST.get('client')
        
        # Simple line item extraction (mvp: 1 item or simple parsing)
        # Assuming UI sends list of items, but for HTML form, let's assume 1 main item for now
        # OR multiple items via naming convention item_desc_1, item_qty_1...
        
        line_items = []
        # Support up to 5 items for MVP
        for i in range(1, 6):
            desc = request.POST.get(f'item_description_{i}')
            if desc:
                line_items.append({
                    'description': desc,
                    'quantity': Decimal(request.POST.get(f'item_quantity_{i}') or 0),
                    'unit_price': Decimal(request.POST.get(f'item_price_{i}') or 0),
                })
        
        try:
            estimate = EstimateService.create_estimate(request.user, client_id, data, line_items)
            messages.success(request, "Estimate created successfully.")
            return redirect('estimates:detail', pk=estimate.pk)
        except Exception as e:
            messages.error(request, str(e))
            return self.get(request, *args, **kwargs)

class EstimateApproveView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            EstimateService.approve_estimate(request.user, pk)
            messages.success(request, "Estimate approved.")
        except Exception as e:
            messages.error(request, str(e))
        return redirect('estimates:detail', pk=pk)

class EstimateConvertView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            invoice = EstimateService.convert_to_invoice(request.user, pk)
            messages.success(request, f"Invoice {invoice.invoice_number} created.")
            # Redirect to invoice detail (once implemented) or back to estimate
            # For now back to estimate or invoices list
            return redirect('estimates:detail', pk=pk) 
        except Exception as e:
            messages.error(request, str(e))
            return redirect('estimates:detail', pk=pk)

class EstimatePDFView(LoginRequiredMixin, View):
    def get(self, request, pk):
        try:
            estimate = EstimateService.get_estimate(request.user, pk)
            from apps.estimates.pdf import generate_estimate_pdf
            pdf_path = generate_estimate_pdf(estimate)
            
            from django.http import FileResponse
            return FileResponse(open(pdf_path, 'rb'), content_type='application/pdf')
        except Exception:
             from django.core.exceptions import PermissionDenied
             raise PermissionDenied("Estimate not found or access denied.")
