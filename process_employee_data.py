#!/usr/bin/env python3
"""
Process Employee Verification Data
Script to process the provided employee verification data with comprehensive PII masking
"""

import os
import sys
from pathlib import Path
from employee_verification_processor import EmployeeVerificationProcessor

def process_employee_verification_data():
    """Process the employee verification data provided by the user"""
    
    print("="*70)
    print("PROCESSING EMPLOYEE VERIFICATION DATA")
    print("="*70)
    
    # The employee verification data provided by the user
    employee_data = """Employee Full Name Employee ID Date of In-Person Verification Verified By (RA Name) RA Signature / Initials Authorized By (Supervisor)                    Supervisor Email Date of Authorization Token Serial Number Token Issuance Date
0   Christopher Francis    EMP93203                     2025-06-13           Adriana Lee                      AL               Emily Santos             [REDACTED_EMAIL]            2025-06-10         HT-90386-AL          2025-06-13
1      Margaret Salazar    EMP32537                     2025-06-29        Steven Gilbert                      SG            Jessica Sanders             [REDACTED_EMAIL]            2025-06-28         HT-91521-AL          2025-06-29
2           Tammy Hardy    EMP99952                     2025-06-01        Alicia Coleman                      AC           Micheal Shaw Jr.         [REDACTED_EMAIL]            2025-05-29         HT-91367-AL          2025-06-01
3           Nicole Wade    EMP89956                     2025-06-01        Dorothy Morgan                      DM           Heather Trujillo                  [REDACTED_EMAIL]            2025-05-29         HT-97226-AL          2025-06-01
4             Dawn Wong    EMP95067                     2025-06-01         Jasmine Bates                      JB            Jennifer Nelson              [REDACTED_EMAIL]            2025-05-31         HT-96190-AL          2025-06-01
5      Hannah Rodriguez    EMP55065                     2025-06-29          Ryan Vazquez                      RV          Michael Contreras            [REDACTED_EMAIL]            2025-06-28         HT-95865-AL          2025-06-29
6        Laurie Clayton    EMP36328                     2025-06-24          Amanda Kelly                      AK               Courtney Lee                   [REDACTED_EMAIL]            2025-06-23         HT-98976-AL          2025-06-24
7         Mark Melendez    EMP71600                     2025-06-02        Timothy Moreno                      TM            Brandi Gonzalez                 [REDACTED_EMAIL]            2025-05-30         HT-94852-AL          2025-06-02
8         Connie Rogers    EMP53733                     2025-06-09       Rebecca Coleman                      RC                     Guy Yu                 [REDACTED_EMAIL]            2025-06-06         HT-93290-AL          2025-06-09
9          Robert Russo    EMP83247                     2025-06-24         Daisy Barrera                      DB               Amy Campbell                  [REDACTED_EMAIL]            2025-06-22         HT-92160-AL          2025-06-24
10        Taylor Miller    EMP95081                     2025-06-19      Mrs. Tina Thomas                     MTT          Christopher Jones                 [REDACTED_EMAIL]            2025-06-16         HT-95215-AL          2025-06-19
11       David Schwartz    EMP61218                     2025-06-21      Alfred Donaldson                      AD              Brianna Evans                   [REDACTED_EMAIL]            2025-06-19         HT-91017-AL          2025-06-21
12        George Lucero    EMP33145                     2025-06-22    Allison Washington                      AW              Holly Coleman                  [REDACTED_EMAIL]            2025-06-20         HT-90967-AL          2025-06-22
13            Roy Blake    EMP94400                     2025-06-12         Brooke Larson                      BL              James Russell         [REDACTED_EMAIL]            2025-06-11         HT-99247-AL          2025-06-12
14      Trevor Gonzalez    EMP89626                     2025-07-01        Allison Harris                      AH             Taylor Vasquez                 [REDACTED_EMAIL]            2025-06-29         HT-94058-AL          2025-07-01
15      Jason Dominguez    EMP65654                     2025-06-19            David Luna                      DL            Darrell Watkins                [REDACTED_EMAIL]            2025-06-18         HT-97695-AL          2025-06-19
16      Nicholas Morris    EMP12431                     2025-06-30         William Evans                      WE               Kelli Barker                [REDACTED_EMAIL]            2025-06-27         HT-95389-AL          2025-06-30
17   Charles Joseph DDS    EMP70911                     2025-06-25          Dennis Silva                      DS               Dylan Vaughn                 [REDACTED_EMAIL]            2025-06-22         HT-97232-AL          2025-06-25
18       Sherry Roberts    EMP10345                     2025-06-14    Tiffany Washington                      TW              Joshua Butler                    [REDACTED_EMAIL]            2025-06-13         HT-97928-AL          2025-06-14
19     Natalie Crawford    EMP18988                     2025-06-14            Susan Hill                      SH                Shawn Moore             [REDACTED_EMAIL]            2025-06-11         HT-93892-AL          2025-06-14
20      Lindsay Holland    EMP73399                     2025-06-02         Joseph Gordon                      JG                Larry Perry          [REDACTED_EMAIL]            2025-05-30         HT-90189-AL          2025-06-02
21         Patricia Lee    EMP93948                     2025-06-16          Jordan Burns                      JB             Kathryn Howard               [REDACTED_EMAIL]            2025-06-13         HT-91341-AL          2025-06-16
22     Christopher Diaz    EMP66905                     2025-06-04       Michele Johnson                      MJ              Jason Wheeler                  [REDACTED_EMAIL]            2025-06-01         HT-90041-AL          2025-06-04
23         Mary Bonilla    EMP30696                     2025-06-27            Wayne Cole                      WC                 Kayla Bird             [REDACTED_EMAIL]            2025-06-24         HT-98324-AL          2025-06-27
24       Jamie Gonzalez    EMP99106                     2025-06-06       Vanessa Spencer                      VS              Anthony Keith                  [REDACTED_EMAIL]            2025-06-05         HT-99344-AL          2025-06-06
25        Sandra Thomas    EMP47454                     2025-06-24          Maria Nelson                      MN                Erin French            [REDACTED_EMAIL]            2025-06-21         HT-90191-AL          2025-06-24
26           Sandra Kim    EMP88162                     2025-06-22      Alexandra Burton                      AB             Joseph Huffman        [REDACTED_EMAIL]            2025-06-21         HT-94556-AL          2025-06-22
27      Morgan Williams    EMP82226                     2025-06-21            Jason Gill                      JG                Joan Harris         [REDACTED_EMAIL]            2025-06-18         HT-93653-AL          2025-06-21
28         Nathan James    EMP93437                     2025-06-13           Tara Bryant                      TB                  Sarah Lee                   [REDACTED_EMAIL]            2025-06-12         HT-98856-AL          2025-06-13
29     Heather Sullivan    EMP79753                     2025-06-30            James Shaw                      JS              Joshua Barton          [REDACTED_EMAIL]            2025-06-29         HT-99200-AL          2025-06-30
30  Christopher Johnson    EMP72447                     2025-06-20         Michael Brown                      MB             Donald Rowland             [REDACTED_EMAIL]            2025-06-18         HT-91618-AL          2025-06-20
31        Amanda Taylor    EMP91574                     2025-06-18    Valerie Villanueva                      VV           Ethan Richardson          [REDACTED_EMAIL]            2025-06-16         HT-99977-AL          2025-06-18
32    Mr. Kenneth Lopez    EMP19217                     2025-06-12     Phillip Alexander                      PA               Keith Landry       [REDACTED_EMAIL]            2025-06-11         HT-91961-AL          2025-06-12
33        James Gilbert    EMP80490                     2025-06-07       William Johnson                      WJ               Alex Skinner              [REDACTED_EMAIL]            2025-06-04         HT-99258-AL          2025-06-07
34   Catherine Peterson    EMP43226                     2025-06-17             Adam Byrd                      AB            Jeffrey Sanford       [REDACTED_EMAIL]            2025-06-16         HT-91982-AL          2025-06-17
35       Vincent Hughes    EMP44462                     2025-06-09           Daniel Bond                      DB   Mrs. Kathryn Williams MD                  [REDACTED_EMAIL]            2025-06-06         HT-92635-AL          2025-06-09
36        Angel Schultz    EMP18054                     2025-06-21          Edward Smith                      ES               Ashley Jones                  [REDACTED_EMAIL]            2025-06-19         HT-97270-AL          2025-06-21
37      Brian Zimmerman    EMP44475                     2025-06-17         Juan Thompson                      JT            Tyler Gutierrez                  [REDACTED_EMAIL]            2025-06-16         HT-93754-AL          2025-06-17
38          Alan Henson    EMP51381                     2025-06-20          Jimmy Martin                      JM        Christopher Sanchez                [REDACTED_EMAIL]            2025-06-17         HT-98697-AL          2025-06-20
39         Laura Benton    EMP23101                     2025-06-20            Megan Hall                      MH               Andrew Jones                 [REDACTED_EMAIL]            2025-06-18         HT-96853-AL          2025-06-20
40        Carla Krueger    EMP62118                     2025-06-26      Savannah Proctor                      SP             Robert Schmidt                [REDACTED_EMAIL]            2025-06-24         HT-91530-AL          2025-06-26
41         Paul Vasquez    EMP37149                     2025-06-16           Rebecca Lee                      RL          Kenneth Hernandez           [REDACTED_EMAIL]            2025-06-15         HT-95581-AL          2025-06-16
42        Nicole Becker    EMP60881                     2025-06-09          Daniel Davis                      DD               Yesenia Diaz                  [REDACTED_EMAIL]            2025-06-08         HT-96551-AL          2025-06-09
43   Samantha Armstrong    EMP15282                     2025-06-24          Ashley Brown                      AB             Nicholas Simon     [REDACTED_EMAIL]            2025-06-21         HT-99984-AL          2025-06-24
44        Dean Campbell    EMP17233                     2025-06-13         John Martinez                      JM          Michelle Gonzalez             [REDACTED_EMAIL]            2025-06-12         HT-92287-AL          2025-06-13
45      Christina Myers    EMP57691                     2025-06-23         Julie Johnson                      JJ             Nicole Hampton             [REDACTED_EMAIL]            2025-06-20         HT-99842-AL          2025-06-23
46        Annette Allen    EMP11717                     2025-06-25         Jamie Spencer                      JS             Morgan Gardner         [REDACTED_EMAIL]            2025-06-22         HT-91507-AL          2025-06-25
47         Scott Torres    EMP59501                     2025-06-05             Ann Hanna                      AH                 Susan Rice               [REDACTED_EMAIL]            2025-06-03         HT-93293-AL          2025-06-05
48        Heather Jones    EMP16269                     2025-06-29         Pamela Bryant                      PB               Donna Daniel                [REDACTED_EMAIL]            2025-06-28         HT-91919-AL          2025-06-29
49         Jeanne White    EMP95124                     2025-06-18       Brandon Jackson                      BJ           Richard Robinson              [REDACTED_EMAIL]            2025-06-15         HT-92481-AL          2025-06-18
50        Linda Simpson    EMP89565                     2025-06-09      Collin Cervantes                      CC            Craig Alexander             [REDACTED_EMAIL]            2025-06-07         HT-95085-AL          2025-06-09
51         Andrea Adams    EMP90997                     2025-06-14         Steven Fuller                      SF              Teresa Martin                  [REDACTED_EMAIL]            2025-06-13         HT-95544-AL          2025-06-14
52         Heidi Duncan    EMP57989                     2025-06-30         Jennifer Lang                      JL            Stephen Johnson  [REDACTED_EMAIL]            2025-06-29         HT-93743-AL          2025-06-30
53        Heather Perry    EMP69903                     2025-06-04        Andrea Sherman                      AS              Cynthia Cross                [REDACTED_EMAIL]            2025-06-03         HT-99641-AL          2025-06-04
54       Jonathan Burns    EMP64366                     2025-06-14         Michael Scott                      MS                 Daisy Knox           [REDACTED_EMAIL]            2025-06-13         HT-91882-AL          2025-06-14
55        Haley Dickson    EMP91924                     2025-06-30          Monica Brown                      MB            Sarah Mccormick                   [REDACTED_EMAIL]            2025-06-27         HT-90234-AL          2025-06-30
56       Margaret Jones    EMP18861                     2025-06-02     Samantha Anderson                      SA                Karen Estes                 [REDACTED_EMAIL]            2025-06-01         HT-91355-AL          2025-06-02
57        Deanna Hansen    EMP55759                     2025-06-22          Robert Scott                      RS            Amy Campbell MD               [REDACTED_EMAIL]            2025-06-19         HT-97172-AL          2025-06-22
58          Cheryl King    EMP72039                     2025-06-28           Tara Pierce                      TP                 Eric Novak                 [REDACTED_EMAIL]            2025-06-25         HT-96130-AL          2025-06-28
59       Jessica Kelley    EMP64890                     2025-06-26        Karen Copeland                      KC             Steven Jenkins                   [REDACTED_EMAIL]            2025-06-23         HT-92756-AL          2025-06-26
60        Donald Graves    EMP98021                     2025-06-10          Megan Thomas                      MT           Jeffery Mcdonald                  [REDACTED_EMAIL]            2025-06-07         HT-91767-AL          2025-06-10
61      Kimberly Barron    EMP20027                     2025-06-01          Brandy Perez                      BP        Stephanie Mcpherson               [REDACTED_EMAIL]            2025-05-31         HT-96723-AL          2025-06-01
62          Taylor Cook    EMP68293                     2025-06-03        Matthew Wagner                      MW                 Tina Welch                  [REDACTED_EMAIL]            2025-05-31         HT-97784-AL          2025-06-03
63           Jared Wood    EMP25756                     2025-06-05           Andrea Todd                      AT         Mary Dominguez DVM                 [REDACTED_EMAIL]            2025-06-02         HT-97483-AL          2025-06-05
64           Rita Lopez    EMP99658                     2025-06-17      Mr. David Martin                     MDM         Jonathan Robertson                   [REDACTED_EMAIL]            2025-06-16         HT-90317-AL          2025-06-17
65        Nicole Oliver    EMP33809                     2025-06-10          Adrian White                      AW                Jacob Avila                 [REDACTED_EMAIL]            2025-06-08         HT-92709-AL          2025-06-10
66      Shannon Herrera    EMP16694                     2025-06-11         Alexis Barker                      AB            Frederick Green         [REDACTED_EMAIL]            2025-06-09         HT-96307-AL          2025-06-11
67     Ronald Schroeder    EMP17950                     2025-06-07         Laura Walters                      LW             Logan Cisneros                  [REDACTED_EMAIL]            2025-06-06         HT-91647-AL          2025-06-07
68       Joseph Johnson    EMP85706                     2025-06-01          Karen Martin                      KM                Sean Martin              [REDACTED_EMAIL]            2025-05-30         HT-98315-AL          2025-06-01
69       Brandon Cooper    EMP52935                     2025-06-12         Renee Shields                      RS         Christopher Miller            [REDACTED_EMAIL]            2025-06-11         HT-96904-AL          2025-06-12
70      Tyler Robertson    EMP53163                     2025-06-18          Susan Harris                      SH                 Jay Ortega                    [REDACTED_EMAIL]            2025-06-16         HT-98928-AL          2025-06-18
71       Jessica Austin    EMP38577                     2025-06-13      Cynthia Clark MD                     CCM              Mary Phillips                [REDACTED_EMAIL]            2025-06-12         HT-90154-AL          2025-06-13
72         Erin Ferrell    EMP90273                     2025-06-03         Antonio Doyle                      AD               Casey Howard                  [REDACTED_EMAIL]            2025-06-01         HT-95352-AL          2025-06-03
73       Amanda Chapman    EMP55818                     2025-06-04       Rebecca Mahoney                      RM             Javier Roberts            [REDACTED_EMAIL]            2025-06-02         HT-96504-AL          2025-06-04
74        Lauren Vargas    EMP45310                     2025-06-10          Kelly Miller                      KM              Alan Phillips                  [REDACTED_EMAIL]            2025-06-07         HT-96376-AL          2025-06-10
75         Kyle Bentley    EMP70154                     2025-06-10         Alan Figueroa                      AF               Juan Johnson                 [REDACTED_EMAIL]            2025-06-09         HT-96764-AL          2025-06-10
76     Dalton Rodriguez    EMP85969                     2025-06-26      Sabrina Williams                      SW                 Wendy Hill                 [REDACTED_EMAIL]            2025-06-23         HT-95573-AL          2025-06-26
77      Anthony Collins    EMP56925                     2025-06-21    Julian Higgins DDS                     JHD          Mr. Johnny Norris        [REDACTED_EMAIL]            2025-06-19         HT-98006-AL          2025-06-21
78            Dave Tran    EMP89170                     2025-06-03           Emily Hayes                      EH             Bobby Humphrey               [REDACTED_EMAIL]            2025-05-31         HT-97055-AL          2025-06-03
79       Cynthia Santos    EMP17676                     2025-06-11        Melissa Holder                      MH               Lisa Benitez                     [REDACTED_EMAIL]            2025-06-08         HT-96430-AL          2025-06-11
80       Jorge Crawford    EMP51925                     2025-06-03        Phillip Murphy                      PM               Paul Sanchez      [REDACTED_EMAIL]            2025-06-01         HT-93097-AL          2025-06-03
81       Jordan Goodwin    EMP41889                     2025-06-23        Richard Pineda                      RP          Kathleen Johnston         [REDACTED_EMAIL]            2025-06-21         HT-91154-AL          2025-06-23
82        Erin Saunders    EMP28360                     2025-06-22            Jose Allen                      JA                 Jim Graves                   [REDACTED_EMAIL]            2025-06-19         HT-98908-AL          2025-06-22
83          Holly Burke    EMP37892                     2025-06-13       Jessica Ramirez                      JR             Charles Macias                   [REDACTED_EMAIL]            2025-06-12         HT-98894-AL          2025-06-13
84  Mr. Michael Higgins    EMP73769                     2025-06-15      Kendra Rodriguez                      KR               Erin Kaufman                    [REDACTED_EMAIL]            2025-06-14         HT-93454-AL          2025-06-15
85        Cody Oconnell    EMP32363                     2025-06-20      Matthew Richmond                      MR                 Lisa Smith          [REDACTED_EMAIL]            2025-06-17         HT-94466-AL          2025-06-20
86        Kyle Mcdaniel    EMP28881                     2025-06-17       Kimberly Turner                      KT        Christopher Wallace                   [REDACTED_EMAIL]            2025-06-16         HT-93080-AL          2025-06-17
87        Monica Larson    EMP55143                     2025-06-18          Adam Ramirez                      AR             Melinda Morris                  [REDACTED_EMAIL]            2025-06-16         HT-90480-AL          2025-06-18
88       Jeremy Jackson    EMP80290                     2025-06-21         Kevin Johnson                      KJ               Todd Johnson               [REDACTED_EMAIL]            2025-06-18         HT-90684-AL          2025-06-21
89         Johnny Payne    EMP92129                     2025-06-21          Carol Howard                      CH               Joshua Jones           [REDACTED_EMAIL]            2025-06-20         HT-96414-AL          2025-06-21
90        Vincent Nunez    EMP59421                     2025-06-23           Robert Byrd                      RB           Virginia Shaffer                 [REDACTED_EMAIL]            2025-06-21         HT-96755-AL          2025-06-23
91     Kimberly Simmons    EMP25154                     2025-06-26        Bryan Copeland                      BC            Johnny Figueroa           [REDACTED_EMAIL]            2025-06-24         HT-93235-AL          2025-06-26
92      Martin Atkinson    EMP42757                     2025-06-20   Christina Rodriguez                      CR             Linda Townsend                [REDACTED_EMAIL]            2025-06-19         HT-98976-AL          2025-06-20
93       Rachel Baldwin    EMP99618                     2025-06-12            Crystal Le                      CL              Kathy Sanders              [REDACTED_EMAIL]            2025-06-09         HT-96207-AL          2025-06-12
94         Connor Lewis    EMP83172                     2025-07-01          Corey Spence                      CS               Jessica Ford                   [REDACTED_EMAIL]            2025-06-28         HT-91650-AL          2025-07-01
95         Stuart Bowen    EMP18659                     2025-06-27        Andrew Whitney                      AW          Jacqueline Porter                 [REDACTED_EMAIL]            2025-06-24         HT-96166-AL          2025-06-27
96       William Fuller    EMP25949                     2025-06-21      Kathleen Marquez                      KM         Mr. Anthony Jarvis        [REDACTED_EMAIL]            2025-06-19         HT-98039-AL          2025-06-21
97       Susan Galloway    EMP73321                     2025-06-19     Alexandra Roberts                      AR             Daniel Collins          [REDACTED_EMAIL]            2025-06-17         HT-98039-AL          2025-06-19
98        Leslie Lester    EMP13317                     2025-06-19        Thomas Stewart                      TS                April Roman                 [REDACTED_EMAIL]            2025-06-16         HT-95926-AL          2025-06-19
99         Patrick Ford    EMP14887                     2025-06-24        Shannon Ingram                      SI              Scott Edwards                [REDACTED_EMAIL]            2025-06-22         HT-92897-AL          2025-06-24"""
    
    # Create output directory
    output_dir = os.path.join(os.getcwd(), "employee_verification_output")
    
    print(f"📁 Output directory: {output_dir}")
    lines_count = len(employee_data.split('\n'))
    print(f"📊 Processing {lines_count} lines of employee verification data...")
    
    try:
        # Initialize processor
        processor = EmployeeVerificationProcessor()
        
        # Process the data
        results = processor.process_employee_data(employee_data, output_dir)
        
        if 'error' in results:
            print(f"❌ Processing failed: {results['error']}")
            return
        
        print("✅ Processing completed successfully!")
        print(f"\n📊 Results Summary:")
        print(f"   Total records processed: {results['total_records']}")
        print(f"   PII items detected and masked: {results['pii_items_detected']}")
        print(f"   Output directory: {results['output_directory']}")
        
        print(f"\n📁 Output Files:")
        for file_type, file_path in results['output_files'].items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ {file_type}: {file_path} ({file_size:,} bytes)")
        
        # Display PII detection summary
        analysis = results['analysis_report']
        print(f"\n🔍 PII Detection Summary:")
        for pii_type, stats in analysis['pii_detection_summary']['pii_statistics'].items():
            if stats['count'] > 0:
                print(f"   {pii_type}: {stats['count']} items detected")
        
        print(f"\n📋 Data Quality Metrics:")
        quality = analysis['data_quality_metrics']
        print(f"   Records with PII: {quality['records_with_pii']}")
        print(f"   Columns with PII: {quality['columns_with_pii']}")
        print(f"   Data completeness: {quality['completeness_score']:.1f}%")
        
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(analysis['recommendations'][:5], 1):
            print(f"   {i}. {rec}")
        
        print(f"\n🎉 Success! Your employee verification data has been processed.")
        print(f"   Check the output directory for masked files and analysis report.")
        
        return results
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

if __name__ == "__main__":
    process_employee_verification_data()
