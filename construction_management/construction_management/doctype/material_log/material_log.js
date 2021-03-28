// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Material Log", {
  validate: function (frm) {},
});


frappe.ui.form.on("Fuel Log Entry", "validate", function (frm) {
  if (parseInt(frm.doc.odometer_reading_engine_hour) < parseInt(frm.doc.previous_reading)) {
    msgprint(__("Current odometer reading should be greater than the previous."));
    validated = false;
    return;
  }
})


frappe.ui.form.on("Fuel Log Entry", "plate", function (frm, cdt, cdn) {
  var d = locals[cdt][cdn];
  var plate = d["plate"];
  var fueltype;
  var itemname;
  var unitprice;
  var latestoddo = 0;

  if ((plate || "").length < 1) return
    
  frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "Equipment Profile",
      name: plate,
    },
    callback: function (data) {
      fueltype = data.message.fuel_type;
      if ((fueltype || "").length < 1) return
      frappe.call({
        method: "frappe.client.get",
        args: {
          doctype: "Fuel",
          filters: { fuel_type: fueltype },
        },
        callback: function (data2) {
          itemname = data2.message.item;
          if ((itemname || "").length < 1) return
          frappe.call({
            method: "frappe.client.get_value",
            args: {
              doctype: "Item Price",
              filters: { item_code: itemname },
              fieldname: ["price_list_rate"]
            },
            callback: function (data3) {
              if (data3.message.price_list_rate) {
                unitprice = data3.message.price_list_rate;
              frappe.model.set_value(
                d.doctype,
                d.name,
                "unit_price",
                unitprice
              );
              } else {
                var doc = frappe.new_doc("Item Price");
                frappe.model.set_value(
                  "Item Price",
                  doc.name,
                  "item_code",
                  itemname
                );
                frappe.show_alert({
                  message: __("The Item you selcect doesn't have Item Price, Create one for it in the dialog"),
                  indicator: 'orange'
                }, 10);
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "plate",
                  ""
                );
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "unit_price",
                  ""
                );
              }
              
            },
          });
        },
      });
    },
  });


});

frappe.ui.form.on("Material Log Entry", "activity", function (frm, cdt, cdn) {
  var doc = locals[cdt][cdn];
  var doc = locals[cdt][cdn];
  var activity = doc["activity"];
  console.log("act: ", activity);
  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Activity Planning",
      fieldname: ["activity_description"],
      filters: {
        name: activity,
      },
    },
    callback: function (data) {
      if (data) {
        data = data.message;
        if (data) {
          frappe.model.set_value(
            doc.doctype,
            doc.name,
            "activity_description",
            data.activity_description
          );
        }
      }
    },
  });
});

frappe.ui.form.on("Material Log Entry", "item", function (frm, cdt, cdn) {
  var doc = locals[cdt][cdn];
  var item = doc["item"];
  var unitprice;

  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Item Price",
      filters: { item_code: item },
      fieldname: ["price_list_rate"],
    },
    callback: function (data) {
      data = data.message;
      if (data.price_list_rate) {
        unitprice = data.price_list_rate;
        frappe.model.set_value(doc.doctype, doc.name, "unit_price", unitprice);
      } else {
        var doc = frappe.new_doc("Item Price");
        frappe.model.set_value(
          "Item Price",
          doc.name,
          "item_code",
          item
        );
        frappe.show_alert({
          message:__("The Item you selcect doesn't have Item Price, Create one for it in the dialog"),
          indicator:'orange'
        }, 10);
        frappe.model.set_value(doc.doctype, doc.name, "unit_price", "");
      }
    },
  });

  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Item",
      fieldname: ["stock_uom"],
      filters: {
        name: item,
      },
    },
    callback: function (data) {
      if (data) {
        data = data.message;
        if (data.stock_uom) {
          frappe.model.set_value(doc.doctype, doc.name, "unit", data.stock_uom);
        }
      }
    },
  });
});

frappe.ui.form.on("Material Log", "onload", function (frm) {
  frm.set_value("date", frappe.datetime.add_days(frappe.datetime.nowdate(), 0));
});

frappe.ui.form.on(
  "Fuel Log Entry",
  "odometer_reading_engine_hour",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var plate = d["plate"];
    var curoddo = d["odometer_reading_engine_hour"];
    var fueltype;
    var itemname;
    var unitprice;
    var latestoddo = 0;
    var lastfuel = 0;

    if (curoddo != "") {
      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Fuel Log Entry",
          fields: ["odometer_reading_engine_hour", "qty"],
          filters: {
            plate: plate,
          },
        },
        callback: function (data) {
          for (var i = 0; i < data.message.length; i++) {
            if (
              latestoddo - 1 <
              data.message[i].odometer_reading_engine_hour - 1
            ) {
              latestoddo = data.message[i].odometer_reading_engine_hour;
              lastfuel = data.message[i].qty;
            }
            if (i + 1 == data.message.length) {
              if (latestoddo == 0) {
                latestoddo = curoddo;
                lastfuel = 0;
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "previous_reading",
                  latestoddo
                );
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "previous_fuel",
                  lastfuel
                );
              } else {
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "previous_reading",
                  latestoddo
                );
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "previous_fuel",
                  lastfuel
                );
              }
              if (curoddo - 1 < latestoddo - 1) {
                msgprint(
                  "<i>Current Engine Hour \\ Odometer reading less than Previous Value\n<i> -\n" +
                    latestoddo +
                    "<i>- Please enter a valid data<i>",
                  "Error"
                );
                frappe.model.set_value(
                  d.doctype,
                  d.name,
                  "odometer_reading_engine_hour",
                  ""
                );
              } else {
                frappe.call({
                  method: "frappe.client.get",
                  args: {
                    doctype: "Equipment Profile",
                    fields: ["standard_fuel_consumption"],
                    filters: {
                      plate: plate,
                    },
                  },
                  callback: function (data) {
                    // console.log(data.message.standard_fuel_consumption)
                    //(d["previous_fuel"]/((d["odometer_reading_engine_hour"]-d["previous_reading"])/data.message.standard_fuel_consumption))*100
                    frappe.model.set_value(
                      d.doctype,
                      d.name,
                      "efficency",
                      (d["previous_fuel"] /
                        ((d["odometer_reading_engine_hour"] -
                          d["previous_reading"]) /
                          data.message.standard_fuel_consumption)) *
                        100
                    );
                  },
                });
              }
            }
          }
        },
      });
    }
  }
);

/*
frappe.model.set_value(d.doctype, d.name, "qty", data.message.fuel);
*/
