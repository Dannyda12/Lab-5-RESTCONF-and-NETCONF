import json
import os
import glob
import xml.etree.ElementTree as ET

REPORT_DIR = "data/reports"
os.makedirs(REPORT_DIR, exist_ok=True)


def log(message):
    with open("logs/lab5.log", "a") as file:
        file.write(message + "\n")


def parse_json_files():
    results = {}

    for filepath in glob.glob("data/restconf_*.json"):
        name = os.path.basename(filepath)

        try:
            with open(filepath) as file:
                results[name] = json.load(file)

            log(f"PARSE_JSON_OK:{name}")

        except Exception as error:
            print(f"JSON parsing failed for {name}: {error}")

    return results


def parse_xml_files():
    results = {}

    for filepath in glob.glob("data/netconf_*.xml"):
        name = os.path.basename(filepath)

        try:
            tree = ET.parse(filepath)
            results[name] = tree.getroot()

            log(f"PARSE_XML_OK:{name}")

        except Exception as error:
            print(f"XML parsing failed for {name}: {error}")

    return results


def main():
    json_results = parse_json_files()
    xml_results = parse_xml_files()

    report = [
        "CISCO LAB 5 - RESTCONF AND NETCONF REPORT",
        "=" * 45,
        "",
        f"RESTCONF files parsed: {len(json_results)}",
        f"NETCONF files parsed: {len(xml_results)}",
        "",
        "RESTCONF RESULTS:",
    ]

    for name in json_results:
        report.append(f"- Successfully parsed {name}")

    report.extend(["", "NETCONF RESULTS:"])

    for name in xml_results:
        report.append(f"- Successfully parsed {name}")

    report.extend([
        "",
        "CONNECTION STATUS:",
        "- RESTCONF: Requests returned HTTP 404.",
        "- NETCONF: Connection to port 830 failed.",
        "Note: Device comparison could not be completed because the Cisco sandbox connections were unsuccessful.",
    ])

    report_path = os.path.join(REPORT_DIR, "lab5_report.txt")

    with open(report_path, "w") as file:
        file.write("\n".join(report))

    log("REPORT_SAVED=lab5_report.txt")
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()