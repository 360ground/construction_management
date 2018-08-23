// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Material Log', {
	validate: function(frm) {

	}
});



  frappe.ui.form.on("Fuel Log Entry", "plate", function(frm,cdt,cdn) {
    var d = locals[cdt][cdn];
    var plate = d["plate"];
    var fueltype;
    var itemname;
    var unitprice;

    frappe.call({
            "method": "frappe.client.get",
            args: {
                doctype: "Equipment Profile",
                name: plate
            },
            callback: function (data) {
            fueltype=data.message.fuel;
            //console.log("Fuel Type Is "+fueltype);

            frappe.call({
            "method": "frappe.client.get",
            args: {
                doctype: "Fuel",
                filters:{'fuel_type': fueltype}
            },
            callback: function (data2) {
            //console.log("Reached Here");
            itemname=data2.message.item;
            //console.log("Item Name Is "+itemname);
            frappe.call({
            "method": "frappe.client.get",
            args: {
                doctype: "Item Price",
                filters:{'item_code': itemname}
            },
            callback: function (data3) {
            unitprice=data3.message.price_list_rate;
            //console.log("Unit Price Is "+unitprice);
            frappe.model.set_value(d.doctype, d.name, "unit_price", unitprice);



            }
        })



            }
        })


            }
        })


});
/*
frappe.model.set_value(d.doctype, d.name, "qty", data.message.fuel);

*/
