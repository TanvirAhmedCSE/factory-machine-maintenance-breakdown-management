{
    'name': 'Factory Machine Maintenance & Breakdown Management',
    'version': '19.0.1.0.0',
    'category': 'Manufacturing/Maintenance',
    'summary': 'Machine Maintenance & Breakdown Management for Textile/Spinning Mills',
    'description': """
Machine Maintenance & Breakdown Management
--------------------------------------------
Manage factory machines, preventive/corrective/emergency maintenance,
breakdown reporting, technician assignment, spare parts usage and
maintenance costs for Textile/Spinning Mills.

Workflow:
Machine -> Maintenance Schedule -> Maintenance Request -> Technician
Assigned -> Repair Started -> Completed
""",
    'author': 'Tanvir',
    'license': 'LGPL-3',
    'depends': ['base', 'mail', 'hr'],
    'data': [
        'security/maintenance_security.xml',
        'security/ir.model.access.csv',
        'data/maintenance_sequence.xml',
        'data/maintenance_cron.xml',
        'views/factory_machine_views.xml',
        'views/maintenance_schedule_views.xml',
        'views/maintenance_request_views.xml',
        'views/machine_breakdown_views.xml',
        'views/maintenance_spare_part_views.xml',
        'views/maintenance_menus.xml',
        'demo/factory_maintenance_demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
