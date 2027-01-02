import importlib.util
import sys
from pathlib import Path

_scripts = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(_scripts))
_spec = importlib.util.spec_from_file_location("contact_buyer", _scripts / "contact_buyer.py")
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_message_xml_escapes_and_addresses_buyer():
    xml = mod.message_xml("123", "bob_1", "Thanks & feedback", "Hi <Bob>")
    assert "<ItemID>123</ItemID>" in xml
    assert "<RecipientID>bob_1</RecipientID>" in xml
    assert "Thanks &amp; feedback" in xml and "Hi &lt;Bob&gt;" in xml
