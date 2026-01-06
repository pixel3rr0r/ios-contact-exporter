import os
import sys
import sqlite3
from typing import Sequence
from argparse import ArgumentParser

def escape(s: str):
    return s.replace(";", r"\;").replace("\r\n", r"\n") if s else ""

class Name:
    def __init__(self, first_name: str, middle_name: str, last_name: str):
        first = escape((first_name or "").strip(", "))
        middle = escape((middle_name or "").strip(", "))
        last = escape((last_name or "").strip(", "))
        self.formatted_name = " ".join(filter(lambda x: x, [first, middle, last]))
        self.vcf_formatted_name = ";".join([last, first, middle, "", ""])

class Contact:
    def __init__(self, name: Name, organization: str):
        self.N = name.vcf_formatted_name
        self.FN = name.formatted_name or escape(organization)
        self.ORG = escape(organization)
        self.TEL = []
        self.EMAIL = []
        self.ADDRESS = []
        self.URL = None

    def add_number(self, number: str, label: int):
        labels = {
            "_$!<Mobile>!$_": 'CELL',
            "_$!<Main>!$_": 'HOME',
            "_$!<Home>!$_": 'HOME',
            "_$!<Work>!$_": 'WORK',
            "iPhone": 'CELL',
        }
        tel_label = labels.get(label, 'CELL')
        self.TEL.append(f"TYPE={tel_label}:{number.replace(' ', '-')}")
    
    def add_email(self, email: str, label: int):
        labels = {
            "_$!<Main>!$_": 'HOME',
            "_$!<Home>!$_": 'HOME',
            "_$!<Work>!$_": 'WORK',
        }
        email_label = labels.get(label, 'HOME')
        self.EMAIL.append(f"TYPE={email_label}:{email}")
    
    def to_vcf(self):
        s = "BEGIN:VCARD\n"
        s += "VERSION:3.0\n"
        s += f"FN:{self.FN}\n"
        s += f"N:{self.N}\n"
        if self.ORG:
            s += f"ORG:{self.ORG}\n"
        for tel in self.TEL:
            s += f"TEL;{tel}\n"
        for email in self.EMAIL:
            s += f"EMAIL;{email}\n"
        if self.URL:
            s += f"URL:{self.URL}\n"
        s += "END:VCARD\n\n"
        return s
    
    def __str__(self):
        return f"<Contact FN={repr(self.FN)} N={repr(self.N)} ORG={repr(self.ORG)} TEL={repr(self.TEL)} EMAIL={repr(self.EMAIL)} WEB={repr(self.URL)}>"


def parse_address_book(fp: str = "./AddressBook.sqlitedb", verbose: bool = False):
    contacts: dict[int, Contact] = {}

    with sqlite3.connect(fp) as con:
        results = con.execute("SELECT ROWID, First, Middle, Last, Organization, property, label, value FROM ABPerson P INNER JOIN ABMultiValue MV ON P.ROWID = MV.record_id").fetchall()
        labels = con.execute("SELECT value FROM ABMultiValueLabel").fetchall()
        for row_id, first_name, middle_name, last_name, organization, property, label, value in results:
            if row_id not in contacts:
                contacts[row_id] = Contact(
                    Name(first_name, middle_name, last_name),
                    organization
                )
            
            if property == 3:
                contacts[row_id].add_number(value, labels[label - 1] if label else None)
            elif property == 4:
                contacts[row_id].add_email(value, labels[label - 1] if label else None)
            elif property == 22:
                contacts[row_id].URL = value
    
    if verbose:
        print(f"Found {len(contacts)} contacts.")
    
    return contacts
        
def export_to_vcf(contacts: list[Contact], fp: str, verbose: bool = False):
    with open(fp, 'w', encoding="UTF-8") as file:
        for i, contact in enumerate(contacts):
            if verbose:
                print(f"Exporting {i + 1}/{len(contacts)}: {contact}")
            file.write(contact.to_vcf())

def main():
    def parse_arguments(arguments: Sequence[str]):
        argument_parser = ArgumentParser("abtovcf")
        argument_parser.add_argument("-i", "--input", help="path to AddressBook.sqlitedb", default="./AddressBook.sqlitedb")
        argument_parser.add_argument("-o", "--output", help="path to vCard output", default="./contacts.vcf")
        argument_parser.add_argument("-v", "--verbose", help="shows extra information", action="store_true")

        return argument_parser.parse_args(args=arguments)
    
    try:
        arguments = parse_arguments(sys.argv[1:])
    except Exception as error:
        sys.stderr.write(f"{str(error)}\n")
        return 1

    if not os.path.exists(arguments.input):
        sys.stderr.write("input path invalid")
        return 1

    contacts = parse_address_book(arguments.input, verbose=arguments.verbose)
    export_to_vcf(contacts.values(), arguments.output, verbose=arguments.verbose)

    return 0

if __name__ == "__main__":
    sys.exit(main())
