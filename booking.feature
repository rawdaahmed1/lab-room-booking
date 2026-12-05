Feature: Book a lab resource fairly and without conflicts
  As a student
  I want the system to enforce the booking rules
  So that nobody is double-booked and resources are shared fairly

  Background:
    Given I am signed in as "student1"

  Scenario: Book a free slot
    When I book "Lab PC-01" on Thursday from "14:00" to "15:00"
    Then the booking is confirmed
    And "Lab PC-01" is busy on Thursday from "14:00" to "15:00"

  Scenario: Overlapping booking is rejected
    Given "student2" has booked "Arduino Kit 03" on Thursday from "10:00" to "11:00"
    When I book "Arduino Kit 03" on Thursday from "10:30" to "11:30"
    Then the booking is refused with "Arduino Kit 03 is already booked from 10:00 to 11:00"

  Scenario: Back-to-back booking is allowed
    Given "student2" has booked "Arduino Kit 03" on Thursday from "10:00" to "11:00"
    When I book "Arduino Kit 03" on Thursday from "11:00" to "12:00"
    Then the booking is confirmed

  Scenario: Same time, different resource is allowed
    Given "student2" has booked "Arduino Kit 03" on Thursday from "10:00" to "11:00"
    When I book "Arduino Kit 02" on Thursday from "10:00" to "11:00"
    Then the booking is confirmed

  Scenario: Booking more than 2 hours a day is rejected
    Given I have booked "Project Room 1" on Thursday from "09:00" to "10:30"
    When I book "Project Room 2" on Thursday from "11:00" to "12:00"
    Then the booking is refused with "You can book at most 2 hours per day. You have 30 minutes left on Thursday"

  Scenario: Cancelled bookings do not count towards the limit
    Given I have booked "Project Room 1" on Thursday from "09:00" to "11:00"
    And I cancel that booking
    When I book "Project Room 2" on Thursday from "11:00" to "12:00"
    Then the booking is confirmed

  Scenario Outline: Invalid times are rejected
    When I book "Lab PC-02" on Thursday from "<start>" to "<end>"
    Then the booking is refused with "<message>"

    Examples:
      | start | end   | message                                          |
      | 15:00 | 14:00 | End time must be after start time                |
      | 07:00 | 08:00 | Bookings are only possible between 08:00 and 20:00 |
