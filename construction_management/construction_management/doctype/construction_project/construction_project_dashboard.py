from frappe import _

def get_data():
	return {
		'heatmap': True,
		'heatmap_message': _('This is based on the Time Sheets created against this project'),
		'fieldname': 'project',
		'transactions': [
			{
				'label': _('Planning'),
				'items': ['Activity Planning', 'Human Resource Request']
			},
			# {
			# 	'label': _('Inception'),
			# 	'items': ['Man Power Transfer', 'Site Facilities Requirements', 'Site Construction']
			# },
			{
				'label': _('Operation'),
				'items': ['Daily Entry', 'Equipment Log', 'Material Log', 'HR Log']
			},
			{
				'label': _('Extension'),
				'items': ['Project Time Extension']
			},
		]
	}
