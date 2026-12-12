import unittest
from types import SimpleNamespace

from src.wandermate_ai.agent import answer_question
from src.wandermate_ai.repository import MockTripRepository


class FakeResponses:
    def __init__(self):
        self.inputs = []

    def create(self, **kwargs):
        self.inputs.append(kwargs['input'])
        if len(self.inputs) == 1:
            call = SimpleNamespace(type='function_call', name='get_trip',
                                   arguments='{"trip_id":"demo-tokyo"}', call_id='call-1')
            return SimpleNamespace(output=[call], output_text='')
        output = self.inputs[-1][-1]
        assert output['type'] == 'function_call_output'
        assert 'Tokyo Highlights' in output['output']
        return SimpleNamespace(output=[SimpleNamespace(type='message')],
                               output_text='Your Tokyo trip has five scheduled activities.')


class AgentTests(unittest.TestCase):
    def test_model_requests_real_tool_and_receives_result(self):
        client = SimpleNamespace(responses=FakeResponses())
        answer = answer_question(MockTripRepository(), 'Read demo-tokyo', client=client)
        self.assertIn('Tokyo', answer)
        self.assertEqual(len(client.responses.inputs), 2)


if __name__ == '__main__':
    unittest.main()
