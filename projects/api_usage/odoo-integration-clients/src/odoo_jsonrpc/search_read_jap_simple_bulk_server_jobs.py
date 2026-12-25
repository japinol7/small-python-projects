"""Example search_read_jap_simple_bulk_server_jobs."""
__author__ = 'Joan A. Pinol  (japinol)'

from pprint import pp

from config import TEST_SERVER_ACCESS_CONFIG
from odoo_jsonrpc.odoo_client import OdooClient


def main():
    """Example of usage for the odoo connection that uses json2.
    The model and fields we use in this example were created just
    for this example, and they do not exist in Odoo Core.
    """
    odoo = OdooClient(**TEST_SERVER_ACCESS_CONFIG).client

    vals = odoo.search_read(
        'jap.simple.bulk.server.job',
        domain=[
            # ('state', 'in', ('pending', 'running')),
            ],
        fields=[],
        order='id desc',
        limit=0)

    pp(vals)


if __name__ == '__main__':
    main()
