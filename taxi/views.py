from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import generic

from .forms import CarForm
from .models import Driver, Car, Manufacturer


@login_required
def index(request):
    """View function for the home page of the site."""

    num_drivers = Driver.objects.count()
    num_cars = Car.objects.count()
    num_manufacturers = Manufacturer.objects.count()

    num_visits = request.session.get("num_visits", 0)
    request.session["num_visits"] = num_visits + 1

    context = {
        "num_drivers": num_drivers,
        "num_cars": num_cars,
        "num_manufacturers": num_manufacturers,
        "num_visits": num_visits + 1,
    }

    return render(request, "taxi/index.html", context=context)


class ManufacturerListView(LoginRequiredMixin, generic.ListView):
    model = Manufacturer
    paginate_by = 5


class CancelUrlMixin:
    def get_safe_url(self, names, use_referer=True):
        possible_urls = [self.request.GET.get(name) for name in names]
        possible_urls.extend(self.request.POST.get(name) for name in names)
        if use_referer and self.request.method == "GET":
            possible_urls.append(self.request.META.get("HTTP_REFERER"))
        for url in possible_urls:
            if url and url_has_allowed_host_and_scheme(
                url,
                allowed_hosts={self.request.get_host()},
                require_https=self.request.is_secure(),
            ):
                return url
        return self.success_url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = self.get_safe_url(("cancel", "next"))
        return context


class ReturnAfterDeleteMixin(CancelUrlMixin):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["return_url"] = self.get_safe_url(("next",))
        return context

    def get_success_url(self):
        return self.get_safe_url(("next",), use_referer=False)


class ManufacturerCreateView(
    LoginRequiredMixin, CancelUrlMixin, generic.CreateView
):
    model = Manufacturer
    fields = ("name", "country")
    success_url = reverse_lazy("taxi:manufacturer-list")


class ManufacturerUpdateView(
    LoginRequiredMixin, CancelUrlMixin, generic.UpdateView
):
    model = Manufacturer
    fields = ("name", "country")
    success_url = reverse_lazy("taxi:manufacturer-list")


class ManufacturerDeleteView(
    LoginRequiredMixin, ReturnAfterDeleteMixin, generic.DeleteView
):
    model = Manufacturer
    success_url = reverse_lazy("taxi:manufacturer-list")


class CarListView(LoginRequiredMixin, generic.ListView):
    model = Car
    paginate_by = 5
    queryset = Car.objects.select_related("manufacturer").order_by("pk")


class CarDetailView(LoginRequiredMixin, generic.DetailView):
    model = Car


class CarCreateView(LoginRequiredMixin, CancelUrlMixin, generic.CreateView):
    model = Car
    form_class = CarForm
    success_url = reverse_lazy("taxi:car-list")


class CarUpdateView(LoginRequiredMixin, CancelUrlMixin, generic.UpdateView):
    model = Car
    form_class = CarForm
    success_url = reverse_lazy("taxi:car-list")


class CarDeleteView(
    LoginRequiredMixin, ReturnAfterDeleteMixin, generic.DeleteView
):
    model = Car
    success_url = reverse_lazy("taxi:car-list")


class DriverListView(LoginRequiredMixin, generic.ListView):
    model = Driver
    paginate_by = 5


class DriverDetailView(LoginRequiredMixin, generic.DetailView):
    model = Driver
    queryset = Driver.objects.all().prefetch_related("cars__manufacturer")
