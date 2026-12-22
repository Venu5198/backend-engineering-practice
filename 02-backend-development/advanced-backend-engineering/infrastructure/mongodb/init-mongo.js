// Runs ONCE when the MongoDB data volume is first initialized.
// Creates the product_db database and an initial products collection.
// Indexes and schema validation will be added explicitly in Stages 6-7.

const productDb = db.getSiblingDB("product_db");

if (!productDb.getCollectionNames().includes("products")) {
  productDb.createCollection("products");
  print("Created collection: product_db.products");
} else {
  print("Collection already exists: product_db.products");
}
