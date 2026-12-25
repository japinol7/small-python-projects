"""Example write_users_set_staging_pwd."""
__author__ = 'Joan A. Pinol  (japinol)'

from config import TEST_SERVER_ACCESS_CONFIG
from odoo_jsonrpc.odoo_client import OdooClient


def main():
    """Example of usage for the odoo connection that uses jsonrpc or xmlrpc.
    Changes the password to 'odoo' for all users.
    It is meant to be used in staging environments.
    """
    odoo = OdooClient(**TEST_SERVER_ACCESS_CONFIG).client

    user_ids = odoo.search(
        'res.users',
        domain=[('id', '>', 1)])

    if not user_ids:
        print('No users found.')
        return

    print(f"Found {len(user_ids)} users.\n"
          "Proceeding to set password to 'odoo' for all users.\n"
          f"user ids: {user_ids}")

    odoo.write(
        'res.users',
        ids=user_ids,
        vals={
            'password': 'odoo',
            },
        )


if __name__ == '__main__':
    main()
