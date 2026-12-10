# Copado Layout Validation Quality Gate

A sophisticated Copado Extension and Custom Quality Gate for Salesforce that prevents developers from accidentally (or maliciously) modifying, reordering, or removing specific restricted sections in Salesforce `Layouts` and `FlexiPages`.

## Features

- **Strict UI Protection:** Validate that critical Layout Sections and FlexiPage Regions remain untouched, in the correct order, or in the exact sequence required.
- **Dynamic Context Resolution:** Intelligently resolves the pipeline ID across different Copado context records (User Story Commit, Promotion, Test, Job Execution) using a custom `copado.ParameterExpressionCallable` Apex class.
- **Advanced SFDX Commits:** Includes highly customized Node.js scripts for SFDX commits, supporting "Clean Pull Requests" via isolation branches and intelligent metadata processing.
- **Delta Static Code Analysis (PMD):** Bundled bash/Node.js scripts to run PMD and parse full SARIF outputs into a *delta* SARIF, highlighting only the newly introduced violations.
- **Robust Testing Framework:** Includes a comprehensive Apex test suite designed to mock Copado Users, Packages, Licenses, and Environments without failing on standard platform limits or license restrictions.

## Architecture

* **Validation Script (`functions/layout_verification.js`)**: A Node.js job step that runs during the Copado pipeline. It compares the base branch and the feature branch, ensuring restricted XML elements are intact.
* **Apex Expression Evaluator (`LayoutValidationDetailsExpression.cls`)**: Injects the active JSON configuration string into the Node.js function dynamically using the dynamic parameter `{$Context.Apex.LayoutValidationDetailsExpression}`.
* **Configuration UI (`layoutValidationECsettings` LWC)**: Provides a user interface on the `copado__ExtensionConfiguration__c` record to define restricted files and sections per pipeline.
* **Python Packaging Script (`scripts/create_package_version.py`)**: Automates 2GP (Second-Generation Package) creation, monitoring, and validation against a stable Salesforce scratch org.

## Installation

### 1. Install via Package (2GP)
You can install the latest compiled version of this extension directly into your Salesforce Org.

**Production / Developer Orgs:**  
Install Package

**Sandbox Orgs:**  
Install Package

*Alternatively, using the Salesforce CLI:*
```bash
sf package install --package 04tWs0000010iJpIAI --target-org <YourOrgAlias> --wait 10
```

### 2. Manual Post-Installation Step
* Because Salesforce cannot package additions to managed picklist fields that are owned by a different namespace (`copado`), you **must manually** add the picklist value `"Layout Validation"` to the `copado__ExtensionTool__c` field on the `copado__ExtensionConfiguration__c` object after installing the package.
* also, add the `"Layout Validation"` picklist values to the test tool field on the quality gate rule object.

## Configuration

1. In Copado, navigate to **Extension Configurations**.
2. Create a new Extension Configuration and select **Layout Validation** as the Extension Tool.
3. Mark the configuration as **Active**.
4. Use the embedded Lightning Web Component (LWC) to map restricted UI components (Layouts and FlexiPages) to the pipeline.

**Example JSON Configuration Payload:**
```json
{
  "pipeline": "a0e1t000003ABC",
  "files": {
    "force-app/main/default/layouts/Account-Account Layout.layout-meta.xml": {
      "keepSequence": true,
      "order": true,
      "sections": ["System Information", "Custom Links"]
    }
  }
}
```

## Development

If you wish to deploy the code from source instead of installing the package:

1. Clone this repository.
2. Ensure you have the Salesforce CLI (`sf`) installed.
3. Authenticate to your target org.
4. Run standard source deployment:
   ```bash
   sf project deploy start --target-org <YourOrgAlias>
   ```

### Running Unit Tests
The Apex test suite utilizes dependency injection and in-memory SOQL mocking to bypass database locks and standard user licensing issues. 
```bash
sf apex run test -l RunLocalTests -w 10
```

## License

MIT License.