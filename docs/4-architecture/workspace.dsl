workspace "Blood donation appointments" "C4 architecture model for blood donation appointment booking" {

    model {
        donor = person "Donor" "Browses open slots, books and cancels donation appointments."
        nurse = person "Nurse" "Manages donation slots and records visit outcomes."
        smsService = softwareSystem "SMS Service" "External SMS gateway sending booking confirmations, cancellations, and reminders." "External System"

        donationSystem = softwareSystem "Blood Donation System" "Schedules blood donation appointments, tracks slot capacity, and manages appointment statuses." {
            webApp = container "Web Booking App" "Provides donor and nurse UI for viewing slots, booking appointments, and managing outcomes." "Web UI"
            apiApp = container "Booking API" "Enforces business rules (slot capacity, single active appointment, lifecycle transitions) and coordinates notifications." "Application Service"
            database = container "Relational Database" "Stores donors, nurses, donation types, donation slots, and appointments." "Database"
        }

        donor -> webApp "Browses slots, books and cancels appointments" "HTTPS"
        nurse -> webApp "Manages slots and records visit outcomes" "HTTPS"
        webApp -> apiApp "Calls booking and slot endpoints" "HTTPS / JSON"
        apiApp -> database "Reads and writes slots, appointments, and donors" "SQL"
        apiApp -> smsService "Sends booking and cancellation notifications" "HTTPS"
        smsService -> donor "Delivers SMS confirmations and reminders" "SMS"
    }

    views {
        systemContext donationSystem "SystemContext" {
            include *
            autoLayout
        }

        container donationSystem "Containers" {
            include *
            autoLayout
        }

        styles {
            element "Person" {
                shape Person
                background #1d4ed8
                color #ffffff
            }
            element "Software System" {
                background #2563eb
                color #ffffff
            }
            element "External System" {
                background #64748b
                color #ffffff
            }
            element "Container" {
                background #0284c7
                color #ffffff
            }
            element "Database" {
                shape Cylinder
                background #0369a1
                color #ffffff
            }
        }
    }

}
