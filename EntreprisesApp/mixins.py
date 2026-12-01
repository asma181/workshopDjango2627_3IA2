from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class TransporteurRequisMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        enterprise = getattr(self.request.user, "entreprise", None)
        return enterprise is not None and enterprise.type_entreprise == "transporteur"


class ChargeurRequisMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        enterprise = getattr(self.request.user, "entreprise", None)
        return enterprise is not None and enterprise.type_entreprise == "chargeur"
