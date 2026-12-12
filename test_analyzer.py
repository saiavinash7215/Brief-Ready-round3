import unittest
from analyzer import analyze_request

class AnalyzerTests(unittest.TestCase):
    def test_extracts_evidence_and_missing_fields(self):
        result = analyze_request('Build a modern shopping website quickly with payment options.')
        self.assertTrue(any('Website' in x['item'] for x in result['confirmed']))
        self.assertTrue(any('shopping' in x['item'].lower() for x in result['confirmed']))
        self.assertTrue(any('modern' in x['item'].lower() for x in result['unclear']))
        self.assertTrue(any('deadline' in x['item'].lower() for x in result['missing']))
        self.assertTrue(all(x.get('evidence') for x in result['confirmed']))

    def test_preserves_original_request(self):
        request = 'Create a website for booking appointments.'
        result = analyze_request(request)
        self.assertEqual(result['original_request'], request)
        self.assertIn(request, result['brief'])

if __name__ == '__main__':
    unittest.main()
