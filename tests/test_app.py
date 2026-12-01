import unittest

from app import app, generate_notes, words


SAMPLE = (
    'Photosynthesis converts sunlight into chemical energy in green plants. '
    'Chlorophyll absorbs light inside the chloroplasts of plant cells. '
    'Plants draw water through their roots and take carbon dioxide from the air. '
    'The process produces glucose that provides energy for growth and development. '
    'Oxygen is released into the atmosphere as a useful byproduct. '
    'Sunlight drives the reactions that support life in many ecosystems.'
)


class NotesTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_and_assets(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Study Notes', response.data)
        for path in ('/static/style.css', '/static/script.js'):
            asset = self.client.get(path)
            self.assertEqual(asset.status_code, 200)
            asset.close()

    def test_generate_valid_material(self):
        response = self.client.post('/generate', json={'text': SAMPLE})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['summary'])
        self.assertGreaterEqual(len(data['key_points']), 5)
        self.assertLessEqual(len(data['key_points']), 8)
        self.assertTrue(data['keywords'])
        self.assertEqual(len(data['questions']), 5)
        for item in data['questions']:
            self.assertIn('__________', item['question'])
            self.assertTrue(item['answer'])

    def test_invalid_and_short_input(self):
        for payload in ({}, {'text': ''}, {'text': 123}, {'text': 'Too short.'}):
            with self.subTest(payload=payload):
                response = self.client.post('/generate', json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.get_json()['error'])
        self.assertEqual(self.client.post('/generate', data='invalid', content_type='application/json').status_code, 400)
        response = self.client.post('/generate', json={'text': 'word ' * 60})
        self.assertEqual(response.status_code, 400)
        self.assertIn('sentences', response.get_json()['error'])

    def test_large_request_is_rejected(self):
        response = self.client.post('/generate', json={'text': 'word ' * 220000})
        self.assertEqual(response.status_code, 413)
        self.assertTrue(response.get_json()['error'])

    def test_text_processing(self):
        self.assertEqual(words('Plants, PLANTS!'), ['plants', 'plants'])
        result = generate_notes(SAMPLE)
        self.assertIn('plants', result['keywords'])
        self.assertEqual(len(result['questions']), 5)
        self.assertIsNone(generate_notes('and the or'))

    def test_debug_disabled(self):
        self.assertFalse(app.debug)


if __name__ == '__main__':
    unittest.main()
