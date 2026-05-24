import pytest
from starlette.websockets import WebSocketDisconnect


def test_websocket_connect_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        event = ws.receive_json()
        assert event["type"] == "user_joined"
        assert event["room_id"] == "python"
        assert event["username"] == "alice"


def test_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Всем привет"})
        message = ws.receive_json()

        assert message["type"] == "message"
        assert message["room_id"] == "python"
        assert message["username"] == "alice"
        assert message["text"] == "Всем привет"


def test_two_clients_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            join_for_alice = alice.receive_json()
            join_for_bob = bob.receive_json()
            assert join_for_alice["type"] == "user_joined"
            assert join_for_bob["type"] == "user_joined"

            alice.send_json({"type": "message", "text": "hello room"})
            msg_alice = alice.receive_json()
            msg_bob = bob.receive_json()

            assert msg_alice["text"] == "hello room"
            assert msg_bob["text"] == "hello room"


def test_isolation_between_rooms(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as py_ws:
        py_ws.receive_json()
        with client.websocket_connect("/ws/rooms/go?username=bob") as go_ws:
            go_ws.receive_json()
            py_ws.send_json({"type": "message", "text": "python only"})
            message = py_ws.receive_json()
            assert message["text"] == "python only"

            go_ws.send_json({"type": "message", "text": "go only"})
            message2 = go_ws.receive_json()
            assert message2["text"] == "go only"


def test_too_long_message_returns_error(client):
    long_text = "x" * 301
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": long_text})
        event = ws.receive_json()

        assert event["type"] == "error"
        assert event["detail"] == "Message is too long"


def test_disconnected_user_not_listed_in_room_users(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        users_response = client.get("/rooms/python/users")
        assert users_response.status_code == 200
        assert users_response.json()["users"] == ["alice"]

    users_after_disconnect = client.get("/rooms/python/users")
    assert users_after_disconnect.status_code == 200
    assert users_after_disconnect.json()["users"] == []


def test_invalid_username_is_rejected(client):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/rooms/python?username=   "):
            pass
