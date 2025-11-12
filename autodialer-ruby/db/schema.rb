# This file is auto-generated from the current state of the database. Instead
# of editing this file, please use the migrations feature of Active Record to
# incrementally modify your database, and then regenerate this schema definition.
#
# This file is the source Rails uses to define your schema when running `bin/rails
# db:schema:load`. When creating a new database, `bin/rails db:schema:load` tends to
# be faster and is potentially less error prone than running all of your
# migrations from scratch. Old migrations may fail to apply correctly if those
# migrations use external dependencies or application code.
#
# It's strongly recommended that you check this file into your version control system.

ActiveRecord::Schema[8.1].define(version: 2025_11_11_160100) do
  create_table "call_entries", force: :cascade do |t|
    t.string "call_sid"
    t.integer "campaign_id", null: false
    t.datetime "completed_at"
    t.datetime "created_at", null: false
    t.datetime "dialed_at"
    t.integer "duration_seconds"
    t.text "notes"
    t.string "phone_number", null: false
    t.boolean "picked_up", default: false
    t.string "provider_status"
    t.string "status", default: "queued", null: false
    t.datetime "updated_at", null: false
    t.index ["call_sid"], name: "index_call_entries_on_call_sid"
    t.index ["campaign_id"], name: "index_call_entries_on_campaign_id"
    t.index ["status"], name: "index_call_entries_on_status"
  end

  create_table "campaigns", force: :cascade do |t|
    t.string "ai_script_model"
    t.integer "completed_contacts", default: 0, null: false
    t.datetime "created_at", null: false
    t.text "description"
    t.integer "failed_contacts", default: 0, null: false
    t.string "name", null: false
    t.text "script"
    t.string "status", default: "draft", null: false
    t.integer "total_contacts", default: 0, null: false
    t.datetime "updated_at", null: false
  end

  add_foreign_key "call_entries", "campaigns"
end
