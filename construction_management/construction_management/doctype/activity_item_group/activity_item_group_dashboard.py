from frappe import _

def get_data():
	return {
		'heatmap': False,
		'fieldname': 'activity_group',
		'transactions': [
			{
				'label': _('Activity'),
				'items': ['Activity Item','Activity Planning']
			}
		]
	}
