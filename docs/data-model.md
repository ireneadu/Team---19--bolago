# BolaGo Data Model

This file describes the models (database tables) BolaGo needs, based on the 15 user stories in [requirements.md](requirements.md). Each model shows its main fields, what they mean, and which stories use it.

It is a starting guide for the code in `models/`, `schemas/`, `routers/` and `services/`. Field names can change while we build, but please keep this file up to date when they do.

**Notes for everyone**

* Every table also has an `id` (primary key), `created_at` and `updated_at`. These are not repeated below.
* Locations are stored as PostGIS points (`geography(Point)`), so we can find things within 50 metres or sort stops by distance.
* Phone numbers are encrypted in the database (Act 843, NFR06).
* Money is stored in pesewas as a whole number (GH₵ 60 is `6000`) to avoid rounding mistakes.
* "FK" means a link to another table.

## Overview

| Area | Models |
|---|---|
| People and log in | User, OtpCode |
| Places | Assembly, Area |
| Households and plans | Household, Plan, Subscription, Payment, ExtraPickup |
| Trucks and routes | Truck, Collector, Route, Stop, MissedPickup, TruckLocation, PickupRating |
| Dumping reports | DumpingReport |
| Recycling | RecyclingRequest, RecyclerArea |
| Messages and records | Notification, AuditLog |

## 1. People and log in

### User
Everyone who logs in: households, collectors, dispatchers, recyclers, moderators, assembly officers and admins. One table with a `role`, instead of a table per type of person.

| Field | Type | Meaning |
|---|---|---|
| full_name | text | Person's name |
| phone | text, unique, encrypted | Used to log in with an SMS code |
| email | text, optional | For receipts |
| role | choice | `household`, `collector`, `dispatcher`, `recycler`, `moderator`, `assembly_officer`, `admin` |
| assembly_id | FK to Assembly, optional | Only for assembly officers, so they see their own assembly's reports |
| is_active | yes or no | Admins can switch accounts off |
| consent_accepted_at | date and time | When the person ticked the consent box at sign up (Act 843) |

Stories: US01, and every story that needs a logged in user.

### OtpCode
The 6 digit codes sent by SMS for sign up and log in.

| Field | Type | Meaning |
|---|---|---|
| phone | text | Number the code was sent to |
| code_hash | text | The code, stored hashed, never as plain text |
| expires_at | date and time | Codes stop working after a few minutes |
| attempts | number | Wrong tries so far. After 3, block for 15 minutes |
| blocked_until | date and time, optional | When the person can try again |

Stories: US01.

## 2. Places

### Assembly
The Municipal or District Assembly that receives dumping reports.

| Field | Type | Meaning |
|---|---|---|
| name | text | For example "La Nkwantanang Madina Municipal Assembly" |
| email | text | Where forwarded reports are sent |

Stories: US12, US13.

### Area
A town or neighbourhood that trucks serve, such as Madina or Adenta. (This can replace `geography` and `community` in the first proposal.)

| Field | Type | Meaning |
|---|---|---|
| name | text | For example "Madina" |
| district | text | District name |
| region | text | Region name |
| assembly_id | FK to Assembly | Each area belongs to exactly one assembly |
| pickup_days | list of days | Days trucks serve this area, for example Tuesday and Friday. A subscription can only pick from these |

Stories: US01, US04, US07, US12.

## 3. Households and plans

### Household
A home that gets waste picked up.

| Field | Type | Meaning |
|---|---|---|
| user_id | FK to User | The account holder |
| area_id | FK to Area | Which area the house is in |
| location | point | Pin on the map |
| landmark | text | For example "Blue gate opposite the church" |

Stories: US01, US02, US05, US06, US07, US15.

(`household_member` from the first proposal is not needed for now, because the SRS only has one account per household.)

### Plan
The pickup plans households can choose.

| Field | Type | Meaning |
|---|---|---|
| name | text | "Weekly" or "Twice a week" |
| pickups_per_week | number | 1 or 2 |
| price_pesewas | number | Monthly price |
| is_active | yes or no | Admins can stop offering a plan |

Stories: US02. (We do not offer a pay per pickup plan. One off pickups use ExtraPickup.)

### Subscription
A household's current plan.

| Field | Type | Meaning |
|---|---|---|
| household_id | FK to Household | Whose subscription |
| plan_id | FK to Plan | Which plan |
| status | choice | `pending_payment`, `active`, `grace`, `paused`, `cancelled` |
| pickup_days | list of days | For example Tuesday. Must be days the household's area offers (Area.pickup_days) |
| next_billing_date | date | When the next monthly charge happens |
| grace_until | date, optional | 7 days after a failed payment. Pickups pause after this |

Stories: US02, US03, US07.

### Payment
Every mobile money payment, for subscriptions and extra pickups.

| Field | Type | Meaning |
|---|---|---|
| household_id | FK to Household | Who paid |
| subscription_id | FK to Subscription, optional | Set for monthly payments |
| extra_pickup_id | FK to ExtraPickup, optional | Set for extra pickup payments |
| amount_pesewas | number | Amount |
| provider_reference | text, unique | Reference from the MoMo sandbox. Being unique stops a repeated callback from charging twice (NFR05) |
| status | choice | `pending`, `successful`, `failed` |

We never store a MoMo PIN.

Stories: US02, US03, US04.

### ExtraPickup
A one off pickup a household pays for.

| Field | Type | Meaning |
|---|---|---|
| household_id | FK to Household | Who asked |
| date | date | Day requested |
| status | choice | `awaiting_payment`, `scheduled`, `done`, `cancelled` |

Stories: US04.

## 4. Trucks and routes

### Truck

| Field | Type | Meaning |
|---|---|---|
| plate_number | text, unique | For example "GT 4521" |
| area_id | FK to Area | Main area it serves |
| max_stops | number | 60 by default |
| is_active | yes or no | Whether it can be given routes |

Stories: US07, US15.

### Collector
Links a collector's user account to a truck.

| Field | Type | Meaning |
|---|---|---|
| user_id | FK to User | The collector |
| truck_id | FK to Truck | The truck they work on |

Stories: US08, US09, US15. (This matches `collector.py` in the first proposal.)

### Route
One truck's list of pickups for one day. (This can replace `assignment` in the first proposal.)

| Field | Type | Meaning |
|---|---|---|
| truck_id | FK to Truck | Which truck |
| date | date | Which day |
| status | choice | `planned`, `in_progress`, `finished` |
| built_by | FK to User | The dispatcher who built it |

Stories: US07, US08.

### Stop
One house on a route. (This can replace `collection` in the first proposal.)

| Field | Type | Meaning |
|---|---|---|
| route_id | FK to Route | Which route |
| household_id | FK to Household | Which house |
| position | number | Place on the route (1, 2, 3 and so on). Not called `order`, because that is a reserved word in SQL |
| kind | choice | `regular`, `extra`, `redo` |
| status | choice | `pending`, `done`, `missed` |
| missed_reason | choice, optional | `gate_locked`, `no_bin_out`, `road_blocked`, `other` |
| photo_path | text, optional | Proof photo. Location data is removed from the file |
| marked_at | date and time, optional | When the collector marked it |
| client_update_id | text, unique, optional | ID made by the collector's phone. If the same update arrives twice during offline sync, the server keeps only one (US10, NFR04) |

Stories: US06, US07, US08, US09, US10, US15.

### MissedPickup
A household's report that their pickup was missed, and the free redo.

| Field | Type | Meaning |
|---|---|---|
| stop_id | FK to Stop | The stop that was missed |
| reported_by | FK to User | The household |
| redo_stop_id | FK to Stop, optional | The new stop added within 48 hours |
| status | choice | `open`, `redo_scheduled`, `resolved` |

Stories: US06.

### TruckLocation
Where a truck is, sent by the collector's phone when it has network.

| Field | Type | Meaning |
|---|---|---|
| truck_id | FK to Truck | Which truck |
| route_id | FK to Route | Which day's route, so only households still waiting on that route can see it |
| location | point | Where it is |
| recorded_at | date and time | When the phone recorded it |

Kept for 7 days, then deleted (Act 843). Only households still waiting on that route can see it.

Stories: US15.

### PickupRating
The household's star rating after a pickup.

| Field | Type | Meaning |
|---|---|---|
| stop_id | FK to Stop, unique | Which pickup. Unique, so each pickup gets only one rating |
| household_id | FK to Household | Who rated |
| stars | number, 1 to 5 | The rating |

Stories: US15.

## 5. Dumping reports

### DumpingReport

| Field | Type | Meaning |
|---|---|---|
| reporter_id | FK to User | Who reported. Only moderators can see this, never the assembly |
| photo_path | text | Photo of the dumping. Faces and car plates blurred |
| location | point | Where it is |
| note | text, optional | "Bags of waste blocking the drain" |
| area_id | FK to Area | Area, which tells us the assembly |
| status | choice | `new`, `duplicate`, `forwarded`, `rejected`, `in_progress`, `cleared`. `in_progress` lets the assembly show they have started |
| duplicate_of_id | FK to DumpingReport, optional | Set when it is within 50 metres of an open report |
| reviewed_by | FK to User, optional | The moderator |
| cleared_photo_path | text, optional | Photo from the assembly after clean up |
| report_number | text, unique | For example "R2041", shown to the reporter |

Stories: US11, US12, US13.

## 6. Recycling

### RecyclingRequest

| Field | Type | Meaning |
|---|---|---|
| household_id | FK to Household | Who flagged plastics |
| bags | number | How many bags |
| materials | list | `bottles`, `water_sachets`, `containers` |
| status | choice | `flagged`, `accepted`, `collected`, `cancelled` |
| recycler_id | FK to User, optional | The recycler who accepted. Only the first one to accept gets it |
| pickup_date | date, optional | Day agreed by the recycler |

The recycler only sees the household's phone number and exact location after accepting.

### RecyclerArea
Links each recycler to the areas they serve, so they only see plastics pickups there.

| Field | Type | Meaning |
|---|---|---|
| recycler_id | FK to User | The recycler |
| area_id | FK to Area | An area they serve |

Each recycler and area pair appears only once.

Stories: US14.

Stories: US14.

## 7. Messages and records

### Notification
Every SMS BolaGo sends.

| Field | Type | Meaning |
|---|---|---|
| user_id | FK to User | Who it was sent to |
| kind | choice | `otp`, `pickup_reminder`, `billing_reminder`, `missed_redo`, `report_update`, `recycling_accepted` |
| message | text | What the SMS said |
| status | choice | `queued`, `sent`, `failed` |
| sent_at | date and time, optional | When it went out |

Stories: US01, US03, US05, US06, US13, US14.

### AuditLog
A record of important actions. It can never be edited.

| Field | Type | Meaning |
|---|---|---|
| actor_id | FK to User | Who did it |
| action | text | For example "forward_report", "build_routes", "payment_received" |
| entity | text | Which table, for example "DumpingReport" |
| entity_id | number | Which row |
| details | JSON | Extra information |

Stories: US12, and payments and route changes.

## How the main models connect

* A **User** with role household has one **Household**, which belongs to one **Area**, which belongs to one **Assembly**.
* A **Household** has one **Subscription** to a **Plan**, and many **Payments**.
* A **Truck** has many **Routes** (one per day). A **Route** has many **Stops**. Each **Stop** is one **Household**.
* A **Collector** links a User to a Truck. The truck sends **TruckLocations** for each **Route** while it runs.
* A missed **Stop** can have a **MissedPickup**, which creates a new redo **Stop**.
* A **DumpingReport** belongs to an **Area**, so we know which **Assembly** to send it to.
* A **RecyclingRequest** links a **Household** to the recycler who accepted it.

## Story checklist

| Story | Models |
|---|---|
| US01 Sign up and log in | User, OtpCode, Household, Area |
| US02 Subscribe and pay | Plan, Subscription, Payment |
| US03 Monthly billing | Subscription, Payment, Notification |
| US04 Extra pickup | ExtraPickup, Payment, Stop |
| US05 Reminders and truck status | Notification, Stop |
| US06 Missed pickup | MissedPickup, Stop, Notification |
| US07 Route lists | Route, Stop, Truck, Subscription |
| US08 Offline route | Route, Stop |
| US09 Mark done or missed | Stop |
| US10 Offline sync | Stop (client_update_id) |
| US11 Report dumping | DumpingReport |
| US12 Moderate and forward | DumpingReport, AuditLog, Assembly |
| US13 Assembly updates status | DumpingReport, Notification |
| US14 Recycling | RecyclingRequest, RecyclerArea, Notification |
| US15 Track my truck | TruckLocation, Stop, PickupRating, Collector |

## Changes after review (3 December 2026)

Agreed with the Tech Lead after the architecture review:

1. Added RecyclerArea to link recyclers to the areas they serve
2. Added route_id to TruckLocation
3. Added consent_accepted_at to User
4. The area sets the possible pickup days and the subscription picks from them
5. Renamed Stop.order to position
6. Added in_progress to DumpingReport status
7. PickupRating.stop_id is unique (one rating per pickup)
8. Dropped the pay per pickup plan
