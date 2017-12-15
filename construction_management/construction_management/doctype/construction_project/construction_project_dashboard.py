from frappe import _

def get_data():
	return {
		'heatmap': True,
		'heatmap_message': _('This is based on the Time Sheets created against this project'),
		'fieldname': 'project',
		'transactions': [
			{
				'label': _('Planning'),
				'items': ['Activity Planning', 'Manpower', 'Equipment Planning', 'Auxiliary Planning', 'Material Planning']
			},
			{
				'label': _('Inception'),
				'items': ['Man Power Transfer', 'Site Facilities Requirements', 'Site Construction']
			},
			{
				'label': _('Operation and Construction'),
				'items': ['Daily Entry']
			}
		]
	}
