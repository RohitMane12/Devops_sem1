/*global gettext, pgettext, get_format, quickElement, removeChildren*/
/*
calendar.js - Calendar functions by Adrian Holovaty
depends on core.js for utility functions like removeChildren or quickElement
*/
'use strict';
{
    const CalendarNamespace = {
        monthsOfYear: [
            gettext('January'),
            gettext('February'),
            gettext('March'),
            gettext('April'),
            gettext('May'),
            gettext('June'),
            gettext('July'),
            gettext('August'),
            gettext('September'),
            gettext('October'),
            gettext('November'),
            gettext('December')
        ],
        monthsOfYearAbbrev: [
            pgettext('abbrev. month January', 'Jan'),
            pgettext('abbrev. month February', 'Feb'),
            pgettext('abbrev. month March', 'Mar'),
            pgettext('abbrev. month April', 'Apr'),
            pgettext('abbrev. month May', 'May'),
            pgettext('abbrev. month June', 'Jun'),
            pgettext('abbrev. month July', 'Jul'),
            pgettext('abbrev. month August', 'Aug'),
            pgettext('abbrev. month September', 'Sep'),
            pgettext('abbrev. month October', 'Oct'),
            pgettext('abbrev. month November', 'Nov'),
            pgettext('abbrev. month December', 'Dec')
        ],
        daysOfWeek: [
            pgettext('one letter Sunday', 'S'),
            pgettext('one letter Monday', 'M'),
            pgettext('one letter Tuesday', 'T'),
            pgettext('one letter Wednesday', 'W'),
            pgettext('one letter Thursday', 'T'),
            pgettext('one letter Friday', 'F'),
            pgettext('one letter Saturday', 'S')
        ],
        firstDayOfWeek: parseInt(get_format('FIRST_DAY_OF_WEEK')),
        isLeapYear: function(year) {
            return (((year % 4) === 0) && ((year % 100) !== 0 ) || ((year % 400) === 0));
        },
        getDaysInMonth: function(month, year) {
            const monthDays = {1:31,2:28,3:31,4:30,5:31,6:30,7:31,8:31,9:30,10:31,11:30,12:31};
            if (month === 2 && CalendarNamespace.isLeapYear(year)) {
                return 29;
            }
            return monthDays[month] || 28;
        },
        draw: function(month, year, div_id, callback, selected) {
            month = parseInt(month);
            year = parseInt(year);

            const today = new Date();
            const todayDay = today.getDate();
            const todayMonth = today.getMonth() + 1;
            const todayYear = today.getFullYear();

            const calDiv = document.getElementById(div_id);
            removeChildren(calDiv);

            const calTable = document.createElement('table');
            quickElement('caption', calTable, CalendarNamespace.monthsOfYear[month - 1] + ' ' + year);
            const tableBody = quickElement('tbody', calTable);

            const isSelectedMonth = selected instanceof Date &&
                selected.getUTCFullYear() === year &&
                (selected.getUTCMonth() + 1) === month;

            function createHeader() {
                const headerRow = quickElement('tr', tableBody);
                for (let i = 0; i < 7; i++) {
                    quickElement('th', headerRow, CalendarNamespace.daysOfWeek[(i + CalendarNamespace.firstDayOfWeek) % 7]);
                }
            }

            function createBlankCells(row, count) {
                for (let i = 0; i < count; i++) {
                    const cell = quickElement('td', row, ' ');
                    cell.className = 'nonday';
                }
            }

            function createDayCell(row, day) {
                let cellClass = '';
                if (day === todayDay && month === todayMonth && year === todayYear) {
                    cellClass = 'today';
                }
                if (isSelectedMonth && day === selected.getUTCDate()) {
                    cellClass = cellClass ? cellClass + ' selected' : 'selected';
                }

                const cell = quickElement('td', row, '', 'class', cellClass);
                const link = quickElement('a', cell, day, 'href', '#');
                link.addEventListener('click', (e) => {
                    e.preventDefault();
                    callback(year, month, day);
                });
            }

            createHeader();

            const startingPos = new Date(year, month - 1, 1 - CalendarNamespace.firstDayOfWeek).getDay();
            const days = CalendarNamespace.getDaysInMonth(month, year);

            let tableRow = quickElement('tr', tableBody);
            createBlankCells(tableRow, startingPos);

            let currentDay = 1;
            for (let i = startingPos; currentDay <= days; i++) {
                if (i % 7 === 0 && currentDay !== 1) {
                    tableRow = quickElement('tr', tableBody);
                }
                createDayCell(tableRow, currentDay);
                currentDay++;
            }

            while (tableRow.childNodes.length < 7) {
                const cell = quickElement('td', tableRow, ' ');
                cell.className = 'nonday';
            }

            calDiv.appendChild(calTable);
        }
    };

    function Calendar(div_id, callback, selected) {
        this.div_id = div_id;
        this.callback = callback;
        const today = new Date();
        this.today = today;
        this.currentMonth = today.getMonth() + 1;
        this.currentYear = today.getFullYear();
        if (selected) this.selected = selected;
    }

    Calendar.prototype = {
        drawCurrent: function() {
            CalendarNamespace.draw(this.currentMonth, this.currentYear, this.div_id, this.callback, this.selected);
        },
        drawDate: function(month, year, selected) {
            this.currentMonth = month;
            this.currentYear = year;
            if (selected) this.selected = selected;
            this.drawCurrent();
        },
        drawPreviousMonth: function() {
            if (this.currentMonth === 1) {
                this.currentMonth = 12;
                this.currentYear--;
            } else {
                this.currentMonth--;
            }
            this.drawCurrent();
        },
        drawNextMonth: function() {
            if (this.currentMonth === 12) {
                this.currentMonth = 1;
                this.currentYear++;
            } else {
                this.currentMonth++;
            }
            this.drawCurrent();
        },
        drawPreviousYear: function() {
            this.currentYear--;
            this.drawCurrent();
        },
        drawNextYear: function() {
            this.currentYear++;
            this.drawCurrent();
        }
    };

    window.Calendar = Calendar;
    window.CalendarNamespace = CalendarNamespace;
}