"""The pre-commit hook must block any value of inventory/, and only those.

Every value below is fake.
"""

from conftest import write

INVENTORY = {
    "inventory/hosts.ini": "[proxmox]\nalpha-host ansible_host=10.77.0.31\n",
    "inventory/group_vars/all/main.yml": """---
user: "user_q1w2e3r4"
key_file: "/home/someone/.ssh/id_test0042"
ssh_port: 41234
initial_user: rootish  # keep
reference: "{{ ssh_port }}"
""",
    "inventory/passwords.txt": "alpha-host user_q1w2e3r4=Pw7fakeValue\n",
}


def check(hook, tmp_path, text, inventory=INVENTORY):
    write(tmp_path, inventory)
    staged = tmp_path / "staged.txt"
    staged.write_text(text, encoding="utf-8")
    return hook.main([str(staged)])


def test_values_are_blocked(hook, tmp_path):
    for value in ("10.77.0.31", "alpha-host", "user_q1w2e3r4", "41234", "Pw7fakeValue"):
        assert check(hook, tmp_path, f"before {value} after\n") == 1, value


def test_parts_of_a_key_path_are_blocked(hook, tmp_path):
    assert check(hook, tmp_path, "ssh -i ~/.ssh/id_test0042\n") == 1
    assert check(hook, tmp_path, "cd /home/someone\n") == 1


def test_clean_file_passes(hook, tmp_path):
    assert check(hook, tmp_path, 'ansible_port: "{{ ssh_port }}"\nport: 22\nroot_ssh_login: "no"\n') == 0


def test_keep_values_are_not_blocked(hook, tmp_path):
    assert check(hook, tmp_path, "initial_user: rootish\n") == 0


def test_whole_words_only(hook, tmp_path):
    assert check(hook, tmp_path, "412345 10.77.0.310 alpha-hosts\n") == 0


def test_the_value_is_never_printed(hook, tmp_path, capsys):
    check(hook, tmp_path, "Pw7fakeValue\n")
    assert "Pw7fakeValue" not in capsys.readouterr().out


def test_no_inventory_means_nothing_to_protect(hook, tmp_path):
    assert check(hook, tmp_path, "anything 10.77.0.31\n", inventory={}) == 0
