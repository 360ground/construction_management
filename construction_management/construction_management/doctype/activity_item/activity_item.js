// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt





function calculateTotal(frm){
	if((frm.doc.unit_rate||"")!=""){
		if((frm.doc.ttl_qty||"")!=""){
			frm.set_value("amount", frm.doc.ttl_qty * frm.doc.unit_rate)
			refresh_field("amount");
		}
	}
}


frappe.ui.form.on('Activity Item', {
	validate: function(frm){
		calculateTotal(frm)
		frappe.validated = true;
	},
	refresh: function(frm) {
		calculateTotal(frm)
	},
	ttl_qty: function(frm){
		calculateTotal(frm)
	},
	unit_rate: function(frm){
		calculateTotal(frm)
	}
});


/**

 frappe.ui.form.on("Material Standard", {
	mat_type: function(frm, cdt,cdn){
		const d = locals[cdt][cdn];
		frappe.call({
			method: "frappe.client.get_value",
			args: {
				doctype: "Item Price",
				filters: { item_code: d.mat_type },
				fieldname: ["price_list_rate"]
			},
			callback: function (data) {
				if (data.message.price_list_rate) {
					const unitprice = data.message.price_list_rate;
					frappe.model.set_value(
						d.doctype,
						d.name,
						"unit_price",
						unitprice
					);
				} else {
					frappe.new_doc("Item Price", {
						item_code: d.mat_type
					}, doc => {
						doc.item_code = d.mat_type
					});
					frappe.show_alert({
						message: __("The Item you select doesn't have Item Price, Create one for it in the dialog"),
						indicator: 'orange'
					}, 10);
				}
			},
		});

	}
})

 */

