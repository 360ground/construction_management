from frappe import _

def get_data():
	return {
		'heatmap': False,
		'transactions': [
			{
				'label': _('Activity'),
				'items': ['Activity Item']
			},
		]
	}
