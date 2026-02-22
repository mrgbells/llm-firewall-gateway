from app.proxy.adapters import ResponsesRequest, responses_to_chat
def test_responses_adapter():
    req = ResponsesRequest(model="mock", input="hello", user="u1")
    chat = responses_to_chat(req)
    assert chat.messages[0].content == "hello"
