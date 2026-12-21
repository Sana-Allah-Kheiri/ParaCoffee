from django.test import Client, TestCase

from lab.models import Lab


class StationViewsTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        home = self.client.get('/')
        self.assertContains(home, '1,000.00')
        self.assertContains(home, 'Developer')
        self.assertContains(home, '1547691333706055860')
        self.assertContains(home, 'Source')
        self.assertContains(home, 'href="https://github.com/Sana-Allah-Kheiri/ParaCoffee" target="_blank"')
        self.assertIn('no-store', home['Cache-Control'])
        self.headers = {'HX-Request': 'true', 'X-CSRFToken': self.client.cookies['csrftoken'].value}

    def order(self, **fields):
        return self.client.post('/order/', fields, headers=self.headers)

    def test_quote_brew_reload_and_independent_sessions(self):
        response = self.order(action='check', espresso=2, sugar=2)
        self.assertContains(response, 'Ready to brew')
        self.assertContains(response, '16 g needed')
        self.assertNotContains(response, '<html')
        self.assertEqual(Lab.objects.get().revision, 0)
        brewed = self.order(action='brew', espresso=2, sugar=2, revision=0)
        self.assertContains(brewed, '2 CUPS BREWED')
        self.assertContains(self.client.get('/'), '64 / 80 g')
        stale = self.order(action='brew', espresso=2, sugar=2, revision=0)
        self.assertContains(stale, 'station changed after this quote')
        self.assertEqual(Lab.objects.get().revision, 1)
        self.assertContains(Client().get('/'), '0 CUPS BREWED')

    def test_upgrade_refill_and_reset(self):
        preview = self.order(action='check', cappuccino=2)
        self.assertContains(preview, 'buy 200 mL')
        self.assertContains(preview, '12.00')
        upgrade = self.order(action='upgrade', cappuccino=2, revision=0)
        self.assertContains(upgrade, '300 / 600 mL')
        self.assertContains(upgrade, '988.00')
        self.assertContains(upgrade, 'Morty’s shopping list')
        refill = self.order(action='refill', cappuccino=2, revision=1)
        self.assertContains(refill, '986.00')
        self.assertContains(refill, '0 / 600 mL')
        self.assertContains(self.order(action='reset', revision=2), 'Tick the confirmation box')
        reset = self.order(action='reset', revision=2, confirm='yes')
        self.assertContains(reset, '1,000.00')
        self.assertContains(reset, '300 / 300 mL')
        self.assertContains(reset, 'No activity yet')

    def test_validation_and_csrf(self):
        response = self.client.post('/order/', {'action': 'brew', 'espresso': 1, 'revision': 0})
        self.assertEqual(response.status_code, 403)
        self.assertContains(self.order(action='check', latte=-1), 'Enter whole numbers')
        self.assertContains(self.order(action='check'), 'Choose at least one cup')
        self.assertEqual(Lab.objects.get().revision, 0)

    def test_forecast_fragment_is_advisory(self):
        response = self.client.get('/', {'day': '2026-06-11', 'forecast_sugar': 3},
                                   headers={'HX-Request': 'true', 'HX-Target': 'forecast'})
        self.assertContains(response, 'ESTIMATED CUPS FOR 2026-06-11')
        self.assertNotContains(response, 'id="station"')
        self.assertIn('HX-Target', response['Vary'])
        self.assertEqual(Lab.objects.get().revision, 0)
        invalid = self.client.get('/', {'day': '2025-01-01'})
        self.assertContains(invalid, 'Choose a date within the forecast window')

    def test_plain_form_fallback(self):
        cookies = {'csrfmiddlewaretoken': self.client.cookies['csrftoken'].value}
        response = self.client.post('/order/', dict(cookies, action='upgrade', latte=2, revision=0), follow=True)
        self.assertContains(response, 'Morty’s shopping list')
        self.assertContains(response, 'Morty expanded: Water ×1, Milk ×1')
