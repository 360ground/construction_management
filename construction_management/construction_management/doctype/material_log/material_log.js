// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Material Log", {
  validate: function (frm) {
  },
});

frappe.ui.form.on("Fuel Log Entry", "plate", function (frm, cdt, cdn) {
  var d = locals[cdt][cdn];
  var plate = d["plate"];
  var fueltype;
  var itemname;
  var unitprice;
  var latestoddo = 0;

  frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "Equipment Profile",
      name: plate,
    },
    callback: function (data) {
      fueltype = data.message.fuel;

      frappe.call({
        method: "frappe.client.get",
        args: {
          doctype: "Fuel",
          filters: { fuel_type: fueltype },
        },
        callback: function (data2) {
          itemname = data2.message.item;
          frappe.call({
            method: "frappe.client.get",
            args: {
              doctype: "Item Price",
              filters: { item_code: itemname },
            },
            callback: function (data3) {
              unitprice = data3.message.price_list_rate;
              frappe.model.set_value(
                d.doctype,
                d.name,
                "unit_price",
                unitprice
              );
            },
          });
        },
      });
    },
  });
});

frappe.ui.form.on("Material Log Entry", "activity", function (frm, cdt, cdn) {
  var doc = locals[cdt][cdn];

  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Activity Planning",
      fields: ["activity_description"],
      filters: {
        name: frm.doc.activity,
      },
    },
    callback: function (data) {
      if (data) {
        data = data.message[1];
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
  var d = locals[cdt][cdn];
  var item = d["item"];
  var unitprice;

  frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "Item Price",
      filters: { item_code: item },
    },
    callback: function (data3) {
      unitprice = data3.message.price_list_rate;
      frappe.model.set_value(d.doctype, d.name, "unit_price", unitprice);
    },
  });

  frappe.model.set_value(d.doctype, d.name, "unit_price", 800);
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
