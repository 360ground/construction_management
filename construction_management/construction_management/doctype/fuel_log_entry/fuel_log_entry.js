// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Fuel Log Entry', {
	validate: function(frm) {
			alert("validate method called");
	}
});


frappe.ui.form.on("Fuel Log Entry", "on_submit", function(frm, cdt, cdn) {
   console.log("GNNA");
   alert("On submit");

})


frappe.ui.form.on("Library Transaction", "plate",
    function(frm) {

frappe.model.set_value(frm.doctype,
                    frm.docname, "fuel_type",
                    "working"
                    )
                    refresh_field('sparepart_cost');
        frappe.call({
            "method": "frappe.client.get",
            args: {
                doctype: "Equipment Profile",
                name: frm.doc.plate
            },
            callback: function (data) {
                frappe.model.set_value(frm.doctype,
                    frm.docname, "fuel_type",
                    data.message.fuel
                    )
            }
        })
    });

