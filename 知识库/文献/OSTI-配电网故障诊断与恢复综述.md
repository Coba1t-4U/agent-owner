# OSTI：配电系统故障诊断、隔离与恢复（综述节选）

- 来源：OSTI（美国能源部科技信息办公室）
- 链接：https://www.osti.gov/pages/servlets/purl/3028284
- 说明：故障诊断/定位研究现状，指出该方向关注不足
- 页数：24

---

IEEE POWER & ENERGY SOCIETY SECTION
Received 3 February 2026, accepted 18 February 2026, date of publication 24 February 2026, date of current version 27 February 2026.
Digital Object Identifier 10.1109/ACCESS.2026.3667471
A Systematic Review on Coordinated Restoration
Strategies for Power Distribution Grids
PEDRO EISENKRAEMER
 1, (Graduate Student Member, IEEE),
LARISSA SOUTO
 1, (Graduate Student Member, IEEE),
LEANDRO BASTIAS2, (Graduate Student Member, IEEE),
AGBOOLA B. ALAO
 1, (Member, IEEE), OLATUNJI ADEYANJU
 4, (Member, IEEE),
BHASKAR MITRA
 3, (Senior Member, IEEE),
MANOHAR CHAMANA
 4, (Senior Member, IEEE),
AND STEPHEN BAYNE
 5, (Senior Member, IEEE)
1Department of Electrical and Computer Engineering, Texas Tech University, Lubbock, TX 79409, USA
2Renewable Energy Program, Texas Tech University, Lubbock, TX 79401, USA
3Pacific Northwest National Laboratory, Richland, WA 99354, USA
4National Wind Institute, Texas Tech University, Lubbock, TX 79409, USA
5Critical Infrastructure Security Institute, Texas Tech University, Lubbock, TX 79416, USA
Corresponding author: Pedro Eisenkraemer (peisenkr@ttu.edu)
ABSTRACT Power distribution grids are increasingly exposed to High-Impact Low-Probability (HILP)
events, which cause widespread disruptions with severe societal and economic impacts. The growing
complexity of modern grids, driven by the integration of distributed energy resources and smart grid
technologies, has introduced new challenges to effective service restoration. While significant research has
explored individual restoration strategies, such as network reconfiguration and microgrid formation, limited
attention has been given to methods in which they can be effectively coordinated. Furthermore, the absence of
systematic review papers addressing this issue hampers the development of cohesive restoration frameworks
capable of addressing the operational complexities of modern grids. This paper presents a systematic review
synthesizing existing knowledge on power grid restoration, identifying key limitations, and highlighting
opportunities for coordinated strategies. By addressing research gaps and emphasizing the integration of
diverse approaches, this study provides critical insights for advancing grid resiliency and recovery, offering
a foundation for future research and practical applications in the face of HILP events.
INDEX TERMS Systematic review, distribution system restoration, co-optimization, resilience, network
reconfiguration, microgrid formation, distributed energy resource dispatch, mobile energy resources, repair
crew routing, demand response.
I. INTRODUCTION
The resiliency of power distribution grids is a cornerstone
of modern society, as disruptions caused by High-Impact
Low-Probability (HILP) events can cascade across essential
services, resulting in widespread societal and economic
impacts [1], [2]. There is growing concern among experts
that the frequency and severity of HILP events could increase
due to factors such as climate change, urbanization, and the
growing complexity of infrastructure systems [3], [4], [5],
[6]. For instance, the Intergovernmental Panel on Climate
The associate editor coordinating the review of this manuscript and
approving it for publication was Ning Kang
 .
Change (IPCC) has reported that even a small increase
in global temperatures can lead to significant changes in
the frequency and intensity of extreme weather events,
which directly impact infrastructure resiliency [7]. Restoring
power after such events, however, could become increasingly
complex, particularly with the advancements in smart grids,
distributed energy resources (DERs), and variable generation.
While these technological advances improve sustainability
and efficiency, they have also introduced unique challenges
for power restoration processes [8], [9].
In recent research, a variety of restoration methods have
been explored to mitigate the impact of large-scale outages.
Network reconfiguration (NR) is a well-studied strategy
30702

 2026 The Authors. This work is licensed under a Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 License.
For more information, see https://creativecommons.org/licenses/by-nc-nd/4.0/ VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
that involves dynamically rerouting power flows to isolate
faults and restore service to unaffected areas [10], [11],
[12]. Microgrid (MG) formation is another method that has
gained attention, allowing sections of the grid equipped with
DERs to operate independently during outages [13], [14].
In addition, DERs, including inverter-based resources and
energy storage systems, can also be leveraged to provide
ancillary services such as voltage regulation, frequency sup-
port, and black-start capability during restoration. Similarly,
mobile energy resources (MER), such as portable energy
storage systems and generators, have been investigated
for their potential to provide temporary support during
restoration efforts [15], [16], [17]. Finally, the deployment
of repair crews (RC) remains a critical element of service
restoration, focusing on repairing damaged infrastructure to
bring systems back online [18], [19]. While some of these
methods are still being developed in research and quickly
evolving, they highlight the potential to address service gaps
during disruptive events.
Despite the breadth of existing approaches, restoring power
continues to be a complex challenge, particularly when
integrating newer technologies [20], [21], [22]. The unique
operational characteristics introduced by the decentralized
nature of modern smart grids require restoration strategies
to not only address specific disruptions but also ensure coor-
dinated operation across the entire grid [6], [8]. In practical
post-disaster restoration, supply-side actions such as NR,
MG formation, and DER dispatch are tightly coupled with
field operations and demand-side measures. Repair crews
assess damage and restore physical connectivity, enabling
reconfiguration and re-energization, while mobile energy
resources can be deployed to support critical loads or
temporary islands before permanent repairs are completed.
In parallel, demand response (DR) can be used to reduce or
shift load, easing operational constraints and allowing DERs,
microgrids, and mobile resources to operate within technical
limits during partial restoration [23]. The effectiveness of
each strategy, therefore, depends on its interaction with
the others, rather than on isolated deployment. Existing
methods provide important building blocks, but a deeper
understanding of how to harmonize and integrate these strate-
gies is needed to fully leverage their potential in real-world
scenarios. Coordinated frameworks that integrate various
restoration methods are, therefore, essential to address the
multi-layer challenges of power system restoration after
HILP events [24].
While there is extensive literature on restoration strategies
for power grids [3], [25], the existing body of knowledge
reveals significant limitations in scope and perspective.
Although integrated approaches to service restoration have
been examined in research papers, highlighting, for instance,
the potential synergies between NR, MG formation, and
other strategies [26], [27], these studies are often limited
in scope and focus on specific applications or scenarios.
Furthermore, they often fail to consider the practical dif-
ficulties of operationalizing these strategies. As a result,
critical operational challenges, such as real-time coordina-
tion, uncertainty in fault location, dynamic crew progress,
and the interaction between demand-side flexibility and
field logistics, remain largely unexamined in an integrated
manner.
These omissions are not merely methodological gaps but
have direct implications for restoration effectiveness. For
example, the absence of real-time or rolling-horizon coordi-
nation limits the applicability of many proposed frameworks
during evolving outage conditions. At the same time, the
lack of joint modeling of DR and RC dispatch overlooks key
mechanisms that utilities rely on to bridge supply shortfalls
during early restoration stages. Consequently, existing frame-
works provide limited guidance on how restoration strategies
interact under realistic operational constraints, making it
difficult for both researchers and practitioners to assess
the feasibility, scalability, and robustness of coordinated
restoration approaches.
Additionally, even though research papers have begun to
explore these dynamics, existing review papers have not
adequately synthesized this knowledge, leaving a fragmented
understanding of restoration approaches. A summary of
recent review papers in this domain, provided in Table 1,
highlights the fragmented nature of existing reviews and
the lack of focus on integrated approaches. Specifically,
Table 1 illustrates that prior reviews typically focus on
individual strategy classes, resilience metrics, or microgrid
operation, while providing limited analysis of cross-strategy
coordination across supply, field, and demand layers. The
absence of a literature review that synthesizes these findings
leaves a significant void in understanding how to harmo-
nize diverse methods into cohesive restoration frameworks.
As modern grids grow increasingly interconnected and com-
plex, a unified synthesis becomes essential for identifying
current gaps and advancing coordinated restoration practices.
Therefore, a literature review addressing this gap would
provide invaluable insights into the potential for holistic
coordinated restoration strategies to enhance grid resiliency
and efficiency.
Motivated by the increasing complexity of post-disaster
distribution system restoration and the fragmented treatment
of coordination in existing studies, this systematic review
aims to contribute to the advancement of power system
restoration by providing a comprehensive analysis of the
coordination of different strategies for service restoration.
The focus of this work is to explore how restoration
strategies are coordinated across supply, field, and demand
layers in post-disaster distribution systems. Specifically, this
systematic review seeks to address the following research
questions: (i) What are the key strategies and methodologies
used in service restoration of power distribution grids after
disruptive events? (ii) How can the coordination of different
restoration strategies be optimized to overcome current
limitations? (iii) What are the critical gaps in existing
research, and how can future studies address them to improve
grid restoration efforts?
VOLUME 14, 2026 30703
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
TABLE 1. Summary of previously published literature reviews.
By examining diverse restoration strategies and their
interdependencies, the study aims to develop a comprehen-
sive understanding of how coordinated efforts can enhance
system recovery. This review is intended to support both
researchers developing coordinated restoration formulations
and utility planners and operators seeking to understand the
practical implications and limitations of existing coordination
approaches. The specific contributions of this review are
highlighted as follows:
• Providing a structured synthesis of coordinated restora-
tion strategies by analyzing how supply-side, field-
side, and demand-side actions are jointly modeled and
integrated across recent literature.
• Quantitatively examining coordination patterns, opti-
mization paradigms, resiliency metrics, and validation
practices
• Highlighting the coordination challenges among various
methodologies and proposing pathways to overcome
them.
• Identifying critical research gaps and outlining future
directions for optimizing restoration efforts in modern
and future power grids.
The remaining structure of this paper is organized as
follows: Section II provides a general explanation of how
power system restoration is performed currently. Section III
details the methodology employed to conduct the systematic
review. Section IV presents the findings derived from the
research. In Section V, the results are analyzed and key
insights are discussed. Section VI explores the current
research gaps and offers perspectives on future developments
for service restoration in power grids. Finally, Section VII
concludes this paper.
II. DISTRIBUTION SYSTEM RESTORATION PROCESS
Restoration in distribution systems is best understood as a
layered and iterative process, where operators must integrate
information from the substation, the field, and the control
room to guide the system from disruption back to stability.
In contrast to planned maintenance or routine service
restoration, which follow predefined procedures and clear
data flows, distribution restoration is characterized by greater
uncertainty, heterogeneous data, and the need to coordinate
diverse actors and resources. This complexity explains why a
wide variety of strategies have been proposed in the literature,
each addressing different parts of the challenge.
The most common restoration techniques include NR,
which isolates faulty areas and reroutes power through
switching operations, and MG formation, where distributed
resources supply local loads within intentional islands.
DER dispatch also plays a key role, as units can be
activated or rescheduled to provide localized energy, stability
support, and ancillary services [37]. Complementing these
supply-oriented actions are strategies focused on the field
and demand sides of restoration [38]. RC dispatch enables
physical repair and progressive grid re-energization [39],
while MER increases flexibility by supplying temporary
generation or storage capacity in areas lacking permanent
assets [40], [41]. DR further supports the process by
adjusting or curtailing loads to mitigate supply shortages and
reduce cold-load pickup (CLPU) effects [42]. In practice,
these approaches are highly interdependent and need to be
coordinated simultaneously, a necessity that motivates much
of the recent research reviewed in this paper.
Fig. 1 (a) provides a holistic framework for this process,
organized into three parts: data sources from the grid and
field, the control center environment where information is
processed, and the optimization engine where strategies are
coordinated. On the left side of Fig. 1 (a), different channels
of situational awareness are depicted. Consumer calls offer
early signals of outages, albeit with limited precision.
Advanced metering infrastructure (AMI) enhances this by
reporting last-gasp and restoration signals, giving visibility
30704 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 1. (a) Distribution system restoration framework. (b) Restoration process flowchart.
into specific feeders and neighborhoods. Furthermore, relay
information from protection devices highlights abnormal
switching events and suggests candidate faulted zones.
Finally, crew reports provide direct ground-level validation
of system conditions and repair progress. Each source brings
complementary strengths and limitations, and together they
form the raw data for decision-making [43].
At the center-top of Fig. 1 (a) is the Advanced Distribution
Management System (ADMS) environment, where this infor-
mation converges. The communications network ensures that
data from disparate channels flows to the control room, where
it is integrated into an operational database. Operators interact
with these inputs through the human–machine interface
(HMI), which also incorporates forecasting modules that
anticipate load, weather impacts, and travel conditions. These
forecasts play a crucial role in anticipating risks, prioritizing
critical loads, and sequencing restoration actions.
The optimization engine, shown at the center-bottom,
represents the decision-making core of the process. Here,
strategies are divided into three domains. To provide a
consistent and reusable structure for synthesizing coordi-
nated restoration strategies, this review adopts a formal
supply-field-demand taxonomy. This taxonomy categorizes
restoration actions according to the system layer they
primarily affect and the type of decision variables they
introduce during post-disruption recovery. On the supply
side, NR, MG formation, and distributed generation resources
are deployed to stabilize and energize the system. On the
field side, RC dispatch and MER allocation ensure that
physical repairs and temporary reinforcements progress in
tandem with operational decisions. Lastly, on the demand
side, DR interventions shape or reduce load, helping to
maintain balance under constrained conditions. While each
domain can be modeled independently, effective restoration
requires cross-domain coordination, as decisions in one
domain directly constrain or enable actions in the others. For
example, switching operations determine crew accessibility,
crew progress affects feasible reconfiguration states, and
demand flexibility alters both supply requirements and
restoration priorities.
The flowchart depicted in Fig. 1 (b) captures the iterative
cycle of restoration. It begins with the initial state of the
system prior to the event, followed by an extreme event
leading to widespread failures. Real-time grid monitoring
and weather event forecasting then update operators on the
evolving situation, supporting fault detection and location
estimation. From there, the optimization engine initiates
restoration by proposing coordinated strategies across the
supply, field, and demand domains. Crew dispatch follows,
enabling physical damage assessment and repair, while repair
status monitoring and metric reporting feed back into the
ADMS to refine the system model. If faults remain, the
loop repeats with updated information and revised strategies.
When all faults are cleared, the process converges to full
system recovery.
As restoration progresses through this iterative cycle, the
performance of the system must be evaluated using clear and
consistent resiliency metrics. In the context of distribution
system restoration, resiliency refers to the ability of the
grid to absorb disturbances, maintain or rapidly reestablish
critical functionality, and recover service over time following
a disruptive event [1]. Unlike traditional reliability analysis,
which focuses on long-term average behavior, restoration-
oriented resiliency assessment emphasizes short-horizon
performance during and after extreme events, explicitly
accounting for interruption frequency, duration, and the
temporal evolution of service restoration.
Commonly used resiliency indices in this context
include adaptations of classical reliability measures and
restoration-specific performance indicators. Frequency and
VOLUME 14, 2026 30705
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
duration based indices, such as the System Average
Interruption Frequency Index (SAIFI) and System Average
Interruption Duration Index (SAIDI) are often employed to
quantify the average number and duration of interruptions
experienced by customers during the event [6]. Energy-based
measures, such as Energy Not Supplied (ENS) and Expected
Energy Not Supplied (EENS), quantify the cumulative unmet
demand over the restoration horizon and provide an aggregate
view of disruption severity [4]. Finally, time-based recovery
indicators, including time to restore a specified fraction of
load or time to restore critical services, also serve as a
direct reflection of the speed of recovery. Practically, these
indices provide complementary perspectives on restoration
effectiveness and form the basis for evaluating coordinated
restoration strategies within the framework illustrated in
Fig. 1.
Altogether, this framework emphasizes that restoration
is not a one-shot intervention but a cycle of monitoring,
decision-making, action, and feedback. It also underscores
the need to integrate multiple strategies and data sources
within a coherent architecture. This perspective provides
the conceptual foundation for the systematic review in the
remainder of this paper, where each strategy and modeling
practice is examined through the lens of this end-to-end
restoration process.
III. METHODOLOGY
Building on the research questions and objectives identified
in Section I, this study adopts a systematic review approach
to provide a structured and unbiased synthesis of existing
knowledge on coordinated restoration strategies for power
distribution systems. A systematic review follows a transpar-
ent and replicable process that enables the comprehensive
identification, evaluation, and integration of prior studies
within a defined scope [44]. This method was chosen to
move beyond anecdotal or fragmented insights, ensuring that
evidence is gathered consistently and assessed objectively.
By systematically mapping the literature, the review reveals
prevailing trends, methodological limitations, and opportu-
nities for integration across diverse restoration approaches.
This structured synthesis offers a stronger foundation for
understanding how coordination can enhance the resilience
and operational efficiency of modern power grids [45], [46].
For this systematic review, an extensive search strategy was
formulated to gather and examine existing studies focused
on coordinated restoration strategies for power distribution
systems. This strategy was tailored for five major databases:
IEEE Xplore, ScienceDirect, MDPI, Scopus, and Web of
Science. The search keywords were constructed to capture
studies that addressed coordination across various restoration
approaches, ensuring a broad and inclusive dataset. The
search covered publications between January 2020 and May
2025, focusing on journal articles published in English.
This period was chosen to ensure the inclusion of the most
recent developments and insights in the field of power grid
restoration. The search terms used included the following
keyword combinations:
• Grid restoration AND Coordination AND Network
reconfiguration
• Grid restoration AND Coordination AND Distributed
generation
• Grid restoration AND Coordination AND Microgrid
• Grid restoration AND Coordination AND Multi-agent
• Grid restoration AND Coordination AND Mobile
Energy resources
• Grid restoration AND Coordination AND Load shed-
ding
• Grid restoration AND Coordination AND Demand
response
• Grid restoration AND Coordination AND Crew dispatch
The selection criteria for this review followed the Preferred
Reporting Items for Systematic Reviews and Meta-Analyses
(PRISMA) guidelines [47]. The initial search identified a
wide range of literature related to grid restoration strategies,
identifying a total of 4,558 papers that spanned diverse
methodologies and approaches within the field. The process
aimed to map existing research and then refine the scope
to include studies focusing on the coordination of two or
more restoration strategies. Articles were included if they
were (i) published in peer-reviewed journals between January
2020 and May 2025, (ii) written in English, and (iii) directly
addressed grid restoration processes with a particular focus
on the coordination of at least two strategies. Only studies
providing detailed methodologies, case studies, or models
were considered. In cases where a study primarily focused
on a single restoration method (e.g., microgrid formation)
but only mentioned additional strategies in a peripheral
or conceptual manner, inclusion was determined based on
whether explicit coordination mechanisms, joint decision
variables, or coupled operational constraints were modeled
or analyzed.
Conversely, the exclusion criteria were defined in the
following manner: Papers were excluded if they were (i) not
in English, (ii) published before 2020, (iii) review journals,
opinion pieces, editorials, or non-peer-reviewed materials,
or (iv) lacking methodological detail or relevance to grid
restoration.
Following the initial searches, 3,069 papers were excluded
as they fell outside the specified publication timeframe.
To maintain the rigor and relevance of this review, the
included studies were subjected to a thorough quality
assessment. Duplicate articles were removed, and abstracts
were meticulously analyzed to ensure alignment with the
study’s objectives. Each research paper underwent a detailed
evaluation based on the inclusion and exclusion criteria,
assessing its relevance, methodological soundness, and
contribution to the understanding of coordinated restoration
strategies. This process resulted in a final selection of
193 high-quality papers for analysis. The final dataset of
193 works consists exclusively of peer-reviewed journal
30706 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
research articles. Review papers and book chapters were
excluded from the systematic analysis and are referenced only
for background and contextual comparison. The stages of
inclusion and exclusion are illustrated in Fig. 2, providing a
clear overview of the systematic review process.
Finally, during the data extraction phase, the selected
193 papers were reviewed to identify and categorize key
information relevant to the study. The extracted data focused
on several critical aspects of restoration strategies, grouped
into thematic areas to ensure clarity and utility:
• General Information: This included titles, authors,
publication years, and journal titles.
• Restoration Strategies and Approaches: Key details
were extracted regarding methodologies used in grid
restoration, including NR, MG formation, MER deploy-
ment, DR mechanisms, and crew dispatch. Specific
implementation strategies, algorithms, and optimization
techniques were recorded to understand their role in
coordinated restoration efforts.
• Metrics and Models: The papers were analyzed for
their consideration of resiliency and electrical network
metrics, fault location methodologies, and simulation
models. This provided insights into the evaluation
frameworks used in the studies.
• Practical Applications: Attention was given to studies
demonstrating real-world applicability, such as state
estimation techniques, real-time implementation, and
operational integration of DER and MG formation.
This structured approach to data extraction ensured a com-
prehensive understanding of the current research landscape,
laying the groundwork for a critical synthesis of coordinated
restoration strategies. The extracted data provided a robust
foundation for identifying gaps, trends, and future research
opportunities in the domain of power distribution grid
restoration.
IV. RESULTS AND INTERPRETATION
The quantitative results presented in this section are
based on descriptive frequency analysis of the reviewed
studies. Because the objective of this systematic review
is to synthesize modeling practices rather than estimate
population-level parameters, percentages are reported to
highlight relative prevalence and dominance patterns among
restoration strategies. Accordingly, the results are interpreted
as indicative trends in the literature rather than statistical
inference, with emphasis on comparative distribution patterns
across strategies.
A. ADOPTION OF RESTORATION STRATEGIES
To establish a consistent baseline, each of the 193 reviewed
studies was examined for explicit mention or modeling of
six core restoration strategies: NR, MG formation, DERs
dispatch, DR, RC dispatch, and MER. A binary tagging
procedure was applied, in which a value of ‘‘1’’ was
assigned when a study discussed, modeled, or implemented
a given strategy, and ‘‘0’’ otherwise. This approach allowed
a consistent comparison across papers with diverse scopes
and methodologies, capturing explicit implementations and
conceptual mentions in review articles. The adoption results
are summarized in Fig. 3, which illustrates the frequency of
each strategy across the reviewed studies.
The results reveal a clear hierarchy in adoption. NR,
MG formation, and DER appear in the majority of papers,
reflecting their long-standing role in resiliency modeling
and the availability of mature optimization frameworks.
The consistent presence of these strategies aligns with
prior reviews that emphasize their central role in enhancing
resiliency. For instance, NR and MG formation remain among
the most widely studied methods due to their ability to isolate
faults and sustain local supply during outages [10], [13], [27].
Similarly, distributed generation is frequently considered
as an important actor of resiliency frameworks, facilitating
localized support under extreme conditions [48], [49], [50].
On the operational side, the literature also highlights the
critical function of RC dispatch [19], [51], DR [52], [53], and
mobile resources [15], [16] as complementary mechanisms
that address logistical and demand-side dimensions of
recovery.
The observation that all six strategies exhibit significant
adoption rates reflects a broader consensus: resilient restora-
tion requires a multi-pronged approach. Instead of privileging
one strategy over another, many studies integrate or at least
acknowledge the relevance of these methods in tandem. This
observation is consistent with recent surveys stressing the
importance of coordinated approaches that bring together
supply-side, field, and demand-oriented actions [6], [24],
[25].
However, although adoption rates appear uniform at
the aggregate level, the depth of implementation varies
significantly. Supply-oriented strategies such as NR, DER
scheduling, and MG formation are typically modeled
with greater technical detail, supported by well-established
optimization frameworks [4], [10]. In contrast, demand-
side approaches, including DR and RC dispatch, are less
frequently represented in dynamic or adaptive formulations,
and are often simplified into static assumptions [53], [54].
This imbalance, discussed further in Section VI, highlights
the need for more realistic and integrated modeling of field
and demand-side operations into restoration models.
B. CO-OCCURRENCE OF RESTORATION METHODS
A conditional probability co-occurrence matrix, shown in
Fig. 4, was constructed to capture how restoration strategies
are commonly combined. In this format, the vertical axis
represents the base strategy, and the horizontal axis indicates
the conditional likelihood of another strategy being present,
given that the base strategy is included in a study. This
approach allows the identification of dominant pairings, near-
absent combinations, and broader coordination patterns.
VOLUME 14, 2026 30707
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 2. Overview of the systematic review inclusion and exclusion process.
FIGURE 3. Adoption rates of six restoration strategies across all reviewed
studies.
The results show that supply-side measures display the
strongest co-occurrence trends. NR and DERs co-occurred
in 91.08% of cases, while MG formation also paired strongly
with DERs at 92.76%. Furthermore, NR and MG formation
were also coordinated in a high percentage, forming a con-
sistent triad of supply-oriented strategies. These results align
with previous surveys that highlight the natural modeling
synergies between DER scheduling, reconfiguration, and MG
operation, which are frequently embedded in mixed-integer
or stochastic optimization frameworks [10], [13], [27],
[48], [51].
In contrast, demand-side and field-oriented strategies
exhibited much weaker co-occurrence patterns. NR was
coordinated jointly with DR in only 15.92% of studies, and
8.70% with RC dispatch. RC itself was rarely combined with
FIGURE 4. Co-occurrence of restoration methods.
DR or MERs, despite its critical importance in practice [19],
[54], [55]. These low percentages suggest that while DR
and RC are recognized as essential during real-world
disruptions, they remain underrepresented in coordinated
modeling efforts.
Certain pairings are almost absent. The combination of
RC + DR, with less than 10% co-occurrence, could indicate
an existing methodological difficulty of jointly representing
behavioral load flexibility and logistical repair routing.
Similarly, MERs co-occurrence with DR’s was limited to
15.29%, reinforcing its marginal role in integrated designs.
By contrast, MERs displayed moderate coordination with
supply-oriented strategies, such as MG formation (95.29%)
and DG (85.88%), suggesting their increasing recognition
30708 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 5. Most common restoration strategy groupings identified in the
literature.
as auxiliary support but still less embedded with demand or
field-side actions [15], [16].
Overall, the findings confirm that coordination is predom-
inantly supply-driven. The DG–NR–MG cluster dominates
co-occurrence patterns, while DR and RC consistently
remain at the margins. Notably, no strategy exhibited strong
co-occurrence with DR or RC, highlighting a gap between
practical needs and current research models. As discussed
further in Section IV, this imbalance underscores the
methodological preference for supply-side optimization and
the pressing need to develop tractable formulations that
integrate demand and field actions alongside established
supply-side measures [6], [53], [56].
C. COMMON STRATEGY GROUPINGS
The coordination of restoration methods was examined
beyond pairwise comparisons, and the dataset was analyzed
for multi-strategy groupings, ranging from two-strategy to
five-strategy integrations. Each study was coded according
to whether specific sets of strategies were implemented
together, enabling the identification of the most recurrent
combinations.
The results indicate that the top five groupings are over-
whelmingly supply-centric. The most common configuration
involved NR, MG formation, and DERs, which appeared
together in more than 20% of the studies. This triad
reflects the methodological alignment of these strategies:
they share optimization structures, particularly mixed-integer
and stochastic formulations. They are routinely modeled as
complementary mechanisms for enhancing grid flexibility
and local self-sufficiency [10], [13], [27], [48], [51]. Adding
MERs and RC to this cluster produced the second most
frequent grouping, suggesting growing but still secondary
attention to transportable support [15], [16]. The five most
common groupings are summarized in Fig. 5, illustrating the
dominance of supply-driven clusters and the comparatively
lower frequency of cross-layer integrations.
Notably, combinations that integrated operational strate-
gies such as DR or RC dispatch were far less common.
Combinations including RC with DER, NR, and MG
appeared in fewer than 20% of studies, and full cross-layer
TABLE 2. Most common restoration strategy groupings and
representative papers.
groupings that bridged supply, demand, and field actions
were rare exceptions. DR-based groupings were even less
represented, seldom exceeding single-digit percentages in
the dataset. This imbalance reinforces the observation that
coordination remains predominantly supply-centric, with
field and demand mechanisms often relegated to simplified
assumptions or sequential processes [19], [53], [57].
The prevalence of DER-focused clusters reveals a literature
that privileges supply-side integration. Indeed, most coordi-
nated efforts in the literature are essentially expansions of the
DG–NR–MG core, sometimes augmented with MERs or RC
dispatch. While this provides robust insights into distributed
resource coordination, it also risks overlooking the practical
role of demand and field operations in the power system
restoration process. Table 2 summarizes existing research
papers that explored the dominant restoration strategy groups.
D. OPTIMIZATION TECHNIQUES
The review also examined the optimization frameworks
applied in restoration coordination. Each study was coded
by extracting the keywords and formulations reported in
their methodology or objective sections. This technique
enables a quantitative overview of the dominant mathematical
techniques and their role in shaping restoration research.
The results indicate mixed-integer linear programming
(MILP) overwhelmingly dominates the field. Across the
dataset, MILP was employed in 97 out of 193 studies
(50.26%), underscoring its position as the preferred modeling
aproach. The popularity of MILP could be attributed to its
suitability for binary decision-making, such as switching,
crew assignment, and resource placement, as well as its
relatively low computational burden compared to more
complex nonlinear alternatives [10], [13], [20]. MILP also
benefits from the availability of well-developed solvers and
its compatibility with distribution system reconfiguration and
DER scheduling problems, making it the default choice for
most studies [4], [6].
Beyond MILP, a smaller but important share of works
adopt mixed-integer second-order cone programming (MIS-
OCP) (17 studies, 8.81%) and mixed-integer quadratic
programming (MIQP) (3 studies, 1.55%), typically in con-
texts where convex relaxations or quadratic cost functions
improve model fidelity [48], [49]. Mixed-integer nonlinear
programming (MINLP) was reported in 7 studies (3.63%),
particularly where nonconvex formulations were unavoid-
able. Meanwhile, MAS-based decentralized control appeared
VOLUME 14, 2026 30709
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 6. Optimization techniques reported across 193 studies.
in 11 studies (5.70%), representing a promising avenue for
distributed, real-time coordination under partial information
settings [26]. The distribution of optimization techniques
across the reviewed studies is summarized in Fig. 6.
These findings reveal that restoration coordination remains
highly MILP-centric, with most ‘‘coordinated’’ efforts
limited to supply-side DER integration. While alternative
approaches such as MISOCP, MINLP, MIQP, or MAS-
based control offer richer modeling capabilities, they remain
comparatively rare in the literature. This methodological
concentration reflects both the strengths of MILP - flexibility,
tractability and solver availability - and the challenges of
extending coordination beyond DER-driven formulations.
E. OPERATIONAL REALISM AND VALIDATION
Beyond the choice of optimization methods, another impor-
tant dimension of the literature is how closely the proposed
strategies reflect operational realities. Only a small fraction of
the reviewed studies report any form of real-time simulation
or hardware-in-the-loop (HIL) testing. For instance, one
work demonstrated an optimal restoration and reconfigu-
ration scheme on a physical MG through real-time HIL
validation [91], while another implemented a framework
that dynamically allocated mobile generators and storage to
critical loads, accounting for transportation delays during
post-disaster recovery [193]. Such implementations remain
the exception, as most studies rely on offline simulations
with no continuous feedback, and even prior reviews have
emphasized this lack of practical, online validation.
Most formulations also assume complete and accurate
system knowledge, like fully known component states, and
deterministic conditions [6]. While many works describe
restoration as a sequential process, in practice, this often
still translates into a single optimization run after the
disruption, without subsequent updates as new information
becomes available. Rolling-horizon and model predictive
control (MPC) approaches that continually revise decisions
as conditions evolve appear only occasionally. Examples
include a rolling-horizon framework where grid damage
assessment through crew patrol is coordinated with restora-
tion decisions [18], and a multi-step MPC formulation that
updates crew dispatch and load pickup in real time [19].
Another area that receives very limited attention is fault
diagnosis and location. Most papers assume that faulted areas
are already identified beforehand, whereas in reality, this
step is critical and can significantly delay restoration. Only
a handful of contributions attempt to address this gap, such
as studies that integrate topology-based state estimation to
identify outage locations [43] or explicitly model crew patrol
for fault detection and damage assessment as part of the
optimization [18]. These efforts report improved situational
awareness and restoration speed by not relying on perfect
initial knowledge, yet they represent only a small share of
the overall literature.
Fig. 7 (a) summarizes the distribution of studies across
the main operational Realism and Validation categories,
including real-time or HIL implementations, approaches that
account for state estimation, and works that integrate fault
diagnosis and location.
F. MODELING AND SIMULATION PRACTICES
Apart from the coordination strategies themselves, an impor-
tant dimension of the literature is the choice of test systems
and the way distribution networks are modeled. Current
literature reveals that most studies rely on relatively small
and widely available IEEE feeders, particularly the 33-bus,
69-bus, and 123-bus systems [194]. These benchmarks are
attractive because they are simple to implement and facilitate
comparison across studies. However, their limited scale and
stylized configurations mean they cannot fully capture the
challenges of real-world systems. Only a small subset of
contributions extends the evaluation to very large feeders
such as the IEEE 8500-bus or utility-specific networks, which
provide greater realism but remain much less common [19],
[71], [168]. In between, some works introduce custom or
modified networks, adding distributed generation or soft open
points to standard IEEE feeders, or developing entirely new
utility-scale models [115], [125]. Custom networks offer
flexibility to reflect local conditions and realistic operating
constraints, yet they often limit replicability since data are
rarely shared and results cannot be directly compared across
studies.
In terms of modeling practices, one recurring challenge
is the representation of network topology. Restoration
must maintain radial operation after switching, yet several
papers highlight that basic formulations may inadvertently
create invalid loops. More rigorous radiality constraints
have therefore been proposed to ensure feasibility under
distribution system rules [70]. Another central choice con-
cerns the power flow model. Many studies adopt linearized
approximations, such as the Linearized DistFlow Model,
to keep optimization problems tractable. Others employ
convex relaxations, notably MISOCP, to more accurately
enforce current and voltage constraints while retaining solv-
ability [147]. A smaller set of contributions explores limited
closed-loop operation, but only under strict voltage-control
and security constraints [146].
CLPU is another aspect with practical importance but
limited coverage. Many works simplify or neglect it, while
30710 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 7. Simulation practices (a) and models (b) across the literature.
a smaller number explicitly model CLPU with staged load
pickup and frequency constraints. Notable examples include
event-driven MPC applied on both modified IEEE-33 feeders
and real 136-node utility systems [19]. Others combine CLPU
representation with repair-crew routing and the use of mobile
resources, demonstrating how operational details can be
embedded into coordinated restoration models [55].
Taken together, these practices reveal a trade-off between
tractability and realism. Standard IEEE feeders and simpli-
fied formulations support comparability and methodological
development, while large-scale or custom networks and
detailed modeling assumptions bring results closer to field
practice but often at the expense of transparency and repro-
ducibility. A balanced approach, combining open benchmark
feeders with larger, more realistic systems and reporting
modeling choices clearly, would strengthen both the rigor and
practical relevance of future work.
G. OBJECTIVE FUNCTIONS AND RESILIENCY METRICS
The definition of the objective function and evaluation
metrics is one of the most important modeling choices in
distribution system restoration studies. To systematically
identify and classify these elements within the literature,
a structured methodology combining text mining and stan-
dardization techniques was developed. Each study was
reviewed individually, and keywords related to optimization
objectives and evaluation metrics were collected and stored
in a dedicated database. To handle the wide range of
terminology used across studies, a classification algorithm
was built. The algorithm first cleaned the text data, adjusting
case, eliminating repetitive language, and grouping phrases
with similar intent (for example, ‘‘maximize restored load’’
and ‘‘maximize total load restoration’’). Regular expressions
were then applied to break down compound phrases. From
there, the extracted elements were sorted into consistent
categories such as ‘‘maximize load restored,’’ ‘‘minimize
operational or restoration cost,’’ and ‘‘minimize system losses
or deviations.’’ This step helped ensure a consistent and
unbiased frequency analysis and enabled clearer comparisons
between papers.
Across the literature, two objective functions were cited
most frequently: maximizing the amount of load restored in
67 studies, and minimizing restoration or operational costs
in 66 studies. The emphasis on restoring load aligns with
the focus of quickly reestablishing supply after disruptions,
particularly to maintain continuity for critical infrastructure
and essential services [10]. At the same time, the frequent
inclusion of cost minimization reflects ongoing concerns
about economic efficiency. This is especially relevant
in real-world scenarios where restoration efforts involve
expensive actions like dispatching crews, activating DER,
or deploying MER [11], [102].
Another widely used objective centers on minimizing
load curtailment or unserved energy. This goal, identified
in 64 studies, is mathematically close to maximizing
load but comes from a different framing. Rather than
emphasizing what’s restored, it highlights what’s lost. This
reliability-based perspective reinforces the field’s concern
with service continuity, especially from the customer’s point
of view [62]. A smaller but noteworthy subset of studies
(23 in total) focused on critical or priority load restoration.
These models assign additional weight to facilities that
serve vital societal functions, including hospitals, emergency
services, and water infrastructure. While not a dominant
theme, this approach provides a more nuanced understanding
of resiliency, one that goes beyond maximizing total energy
and considers the importance of restoring essential services
first [105].
Technical performance also plays a role in some for-
mulations. In 21 studies, objectives were framed around
minimizing electrical losses or deviations in voltage and
frequency. These goals reflect a concern with system stability,
especially during partial restoration or islanding scenarios.
Additional objectives, though less common, show that
other factors could also be considered important during
the restoration process. Reducing switching actions, found
in 15 studies, is often interpreted as a way to reduce
operator burden, cost and equipment stress. Optimization
of RC deployment and routing, featured in ten studies,
introduces a logistical layer that links field operations with
restoration strategy. A few papers explored customer impact
(11 studies), renewable integration (5), environmental impact
(2), or generation and system performance (2). These reflect
an encouraging but still limited awareness of broader societal
and sustainability issues.
Shifting the analyses from objective function to metrics
evaluation, the picture partially echoed the optimization side
but revealed some key gaps, which are better explored under
Section V-D. A word cloud displaying the most frequent
resiliency metrics utilized across the studies is found in Fig. 8.
Load or energy restored was, once again, the most common
metric, appearing in 148 studies. This consistency suggests
that demand restoration continues to serve as the main
benchmark for evaluating model success. Unserved energy
and load curtailment metrics followed, cited in 59 studies.
Time-based metrics, like restoration duration, were noted in
58 papers, and cost-related indicators in 57.
Technical evaluation metrics were more scattered. Volt-
age and frequency deviations was used in 27 studies.
Only 19 studies used explicit resiliency scores or indices
that combine multiple factors. Logistics-related measures
(15 studies) and environmental considerations (5 studies)
VOLUME 14, 2026 30711
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 8. Word cloud of the resiliency metrics.
were even less common. This pattern suggests that while
restoration models often aim for complex, multi-objective
goals, they’re frequently assessed using relatively narrow
indicators, primarily focused on load.
V. DISCUSSION
A. RESTORATION RESEARCH TRENDS
To better understand how coordination has evolved in
recent years, we examined the combinations of strategies
implemented across the reviewed studies and tracked their
frequency over time. This analysis makes it possible to
see not only which approaches dominate the literature, but
also how newer combinations have begun to appear in
the later years of the review period. From 2020 onward,
most contributions placed their emphasis on well-established
strategies such as NR, MG formation, and DERs. These
approaches remained central across the period but were
gradually joined by additional elements, including MERs and
the coordination of field activities. The data suggest that,
while the most common combinations still cluster around tra-
ditional restoration levers, a gradual diversification is visible,
particularly from 2022 onward, when studies increasingly
experimented with a broader mix of strategies. By 2024, the
frequency of works including both mobile resources and crew
logistics rose noticeably, hinting at an expanding interest in
more operationally grounded frameworks. Notably, demand
flexibility remained largely absent across the full period,
reflecting an area where research emphasis has not yet
translated into significant uptake.
A second trend is the adoption of methods from neigh-
boring fields. Techniques from operations research have
informed the modeling of crew movements and logistics, with
routing and scheduling formulations adapted to capture the
spatial constraints of restoration tasks [195], [196], [197].
This infusion has allowed studies to go beyond purely
electrical decision variables and address physical realities
such as travel time and resource availability. In parallel,
computer science and control engineering perspectives have
begun to shape restoration studies. Multi-agent coordina-
tion frameworks and reinforcement learning schemes have
been introduced to handle distributed decision making
under partial information [198], [199], while cyber-physical
systems research has brought in digital twins, advanced
state estimation, and even early HIL demonstrations [200],
[201]. These approaches illustrate how restoration research
is drawing on a wider methodological base to address
complexity that traditional formulations have struggled to
capture.
Recent technological developments also expand the set of
assets capable of supporting post-disaster restoration. Fuel-
cell electric vehicles (FCEVs), for example, have emerged
as mobile and highly controllable energy resources capable
of supplying power during outages through V2G/FCEV-to-
grid interfaces. Recent studies demonstrate their potential to
provide fast-ramping support, extend islanding duration, and
strengthen microgrid resilience during extreme events [202].
Hydrogen-based energy systems have also gained attention
as long-duration, high-density storage solutions. Hybrid
hydrogen-battery configurations offer both rapid response
and extended autonomy, making them promising candidates
for resilience enhancement in isolated or severely damaged
distribution areas [203]. These technological directions illus-
trate the growing variety of flexible supply-side and mobile
resources relevant to coordinated restoration frameworks.
At the same time, several new directions are beginning
to reshape restoration studies. One is the growing call
for benchmark environments that combine comparability
with realism, for example, by pairing small IEEE feeders
with larger utility-scale transmission systems. Another is
the emphasis on cross-domain integration, where power
networks are explicitly coupled with transportation, commu-
nication, or market structures [204], [205], [206]. Finally,
exploratory work is opening unconventional avenues, such
as hybrid frameworks that blend algorithmic optimization
with heuristic or rule-based decision layers [79]. These
signals suggest a slow but noticeable transition from narrowly
focused studies toward more comprehensive and system-level
perspectives on restoration.
B. RESTORATION STRATEGIES COORDINATION GAPS
As seen by the analysis conducted in previous sections,
many different restoration approaches have been proposed
to improve the electrical system response to HILP events.
The patterns observed from collected data, however, indicate
that the body of research have been mostly oriented toward
supply-side strategies. Many studies focus on DERs, NR,
or MG formation [48], [49], [64], while strategies tied
to field logistics or demand-side actions appear more
sporadically [52], [54], [55], [207]. In effect, the literature
portrays a landscape where supply-side measures dominate
the design of restoration frameworks, whereas the field and
demand layers remain comparatively underrepresented. This
30712 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
uneven coverage highlights opportunities for further research
into dimensions of recovery that are less visible in current
models but highly consequential in practice.
This predominance of supply-side strategies coordina-
tion reveals the methodological orientation of the current
literature. Strategies such as NR, DER scheduling, and
MG formation align more naturally with mixed-integer or
stochastic programming frameworks, which makes them
easier to integrate and test [3], [4], [10]. In contrast,
approaches involving crew logistics, MER dispatch, or DR
introduce layers of complexity that are less straightforward
to capture [16]. RC and MER coordination requires explicit
representations of travel times, accessibility constraints, and
inspection uncertainties [208], while DR integration often
depends on behavioral assumptions and temporally adaptive
load adjustments. These additional modeling burdens may
partially explain why field and demand-oriented strategies
have appeared less frequently in coordinated restoration
studies, despite their practical significance during real-world
disruptions.
When RC dispatch is considered, the framework is
typically modeled in a sequential manner, with repairs
determined first and network or DER actions scheduled
afterwards [19], [51]. While this structure reduces problem
complexity, it overlooks the feedback loops that arise in
practice. Similarly, DR is rarely treated as a dynamic
and temporally adaptive mechanism. In most studies, it is
modeled through static curtailment or shedding blocks, rather
than as a flexible process capable of interacting with both
DER availability or RC progress [53], [209]. This limited
representation constrains the potential of these frameworks
to serve as bridging strategies between supply variability and
the evolving pace of repairs. In practice, partial DER support
can reshape crew priorities, and the pace of repairs directly
constrains the range of feasible operating states. Lessons from
past HILP events make these interdependencies clear. During
Hurricane Sandy, as an example, delays in crew mobilization
limited the effectiveness of distributed resources [2]. In the
2021 Texas Freeze, demand adjustments proved critical in
bridging short-term supply shortages before major corridors
could be restored [2], [57]. These experiences suggest that
RC dispatch and DR are not peripheral elements but active
drivers of system recovery, even though their role remains
underdeveloped in most research frameworks.
On another hand, the temporal dimension of coordination
is similarly underexplored [56], [111]. Most reviewed works
adopt static, single-period frameworks based on an initial dis-
ruption snapshot. As mentioned earlier, only a limited amount
of studies adopt rolling-horizon or adaptive approaches in
which DER dispatch, RC routing, MER positioning, and DR
scheduling are updated as new information emerges [18],
[172]. This becomes particularly critical when fault location
uncertainty is taken into account. In reality, HILP events often
trigger multiple failures across the network, and operators
rarely know the exact location or extent of these faults
at the outset. Yet, few studies still explicitly integrate
real-time damage assessment into the restoration process
and coordinate it with other restoration efforts. Given that
the restoration process is inherently time-coupled, driven
by inspection feedback, partial energization, and fluctuating
demand, this omission limits the operational realism of
existing formulations.
Taken together, these patterns suggest that coordination
research has advanced considerably over the past few years
on the supply side but remains comparatively less developed
across field and demand domains. This imbalance risks
overstating the effectiveness of supply-driven solutions, since
in practice the pace of recovery is tightly bound to crew
progress, accessibility constraints, and demand flexibility.
Addressing this gap will require methodological advances
that make RC dispatch, DR, and other underrepresented
strategies more tractable, as well as the development of
dynamic frameworks that capture the evolving interplay
between inspection feedback, partial energization, and shift-
ing demand.
C. MODELING AND OPTIMIZATION LIMITATIONS
As seen in the previous section, a recurrent feature of
the reviewed literature is the dominant implementation of
MILP formulations in power system restoration models.
Possible reasons that could explain why this mathematical
programming method is so widely adopted are the maturity
of MILP-based tools, which have been used extensively
in other fields of study, the relative ease of expressing
linear constraints, and the availability of efficient solvers for
medium-scale problems. However, this methodological con-
venience comes with an important trade-off: the linearization
of inherently nonlinear power system dynamics. As several
works have acknowledged before, linear approximations of
AC power flow or frequency-voltage coupling simplify the
problem formulation, but at the same time obscure important
operational constraints (e.g., voltage stability limits, dynamic
reactive support requirements), potentially limiting the valid-
ity of restoration strategies when implemented in practice
[1], [31].
The implementation of MINLP remains relatively scarce,
appearing in only seven studies, despite its ability to be able
to more faithfully capture the nonlinearities of AC power
flow equations and dynamic interactions between DERs and
network constraints. Similarly, MISOCP is applied in just
17 studies, even though it provides a convex relaxation of AC
power flow that balances fidelity and solvability [27], [130].
Other advanced formulations such as MIQP or hybrid Ben-
ders decomposition with quantum-inspired techniques appear
sporadically, typically in proof-of-concept or small-scale case
studies rather than in large-scale realistic networks.
Another important limitation encountered across the
reviewed papers is the prevalence of centralized optimization
structures. Most of the MILP-based studies are formulated
as system-wide, single-stage decision problems solved in
VOLUME 14, 2026 30713
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
a central control center. While this approach simplifies
coordination among different restoration efforts, it’s likely
to scale poorly when extended to large distribution networks
with thousands of buses. Few works have investigated
decentralized or multi-agent approaches, and those that do
often rely on heuristic or rule-based coordination strategies
rather than rigorous optimization, limiting their ability to
capture system-level trade-offs under stress conditions.
Concomitantly, the vast majority of optimization models in
restoration research remain static and deterministic. A central
challenge in post-disaster distribution system restoration is
that decisions must be made under multiple, interacting
sources of uncertainty. These uncertainties arise from both
physical system damage and the evolving operational envi-
ronment, and they fundamentally shape the feasibility and
effectiveness of coordinated restoration strategies. Structural
and damage-related uncertainties include imperfect knowl-
edge of fault locations, the extent of infrastructure damage,
and component repair requirements immediately following a
disruptive event. In practice, faulted sections are often only
partially known and are progressively identified through crew
patrols, protection signals, and customer reports. Operational
uncertainties stem from the evolving availability of DERs
and mobile energy resources, changing accessibility of
road networks, uncertain crew travel and repair times, and
fluctuating demand recovery profiles influenced by customer
behavior and cold-load pickup effects. Information and
observability uncertainties further complicate restoration,
as measurements, communications, and situational awareness
may be delayed, incomplete, or degraded during extreme
events.
Despite their practical importance, most reviewed studies
simplify or omit these uncertainty sources by assuming
complete system knowledge and deterministic conditions
at the outset of restoration. Only a small number of
studies attempted stochastic MILP or dynamic optimization
frameworks. Similarly, few studies explicitly addressed
multi-stage decision-making under uncertainty, like uncer-
tain fault locations or DER variability. As highlighted in
recent works [5], [172], the lack of temporal modeling
reduces the capacity of the framework to capture sequential
dependencies such as evolving fault information, crew
progress, or changing variable generation profiles. Explicitly
modeling uncertainty and partial observability remains a key
challenge for coordinated restoration research, particularly
for approaches that seek to integrate supply-side actions with
field logistics and demand-side flexibility in a time-coupled
manner.
Overall, optimization modeling has matured in terms of
mathematical sophistication. However, the literature shows
a strong bias toward linear and centralized formulations,
with limited attempts to integrate dynamic, stochastic, or dis-
tributed decision structures. This imbalance suggests that
current models may underestimate the complexity of real-
world restoration, particularly when accounting for interde-
pendent energy and transportation networks, high renewable
variability, and operator decision processes. Addressing these
methodological limitations is therefore central to advancing
the fidelity and practical relevance of restoration research.
D. EVALUATION GAPS
Upon the review of the evaluation metrics utilized to
analyze the performance of power system restoration across
the literature, a number of limitations become apparent.
Although most of the studies report some measure of
restoration effectiveness, utilizing, for example the amount
of energy restored or the costs associated with the restoration
process, the choice and definition of these metrics vary
considerably, even within the same conceptual category. For
instance, the most widely used indicator, load or energy
restored, can be measured in many different ways. Some
works quantify it as the absolute amount of megawatts
served [117], others as a percentage of total demand [124],
and still others as weighted values emphasizing critical
loads [138]. A similar fragmentation exists for unserved
energy or load curtailment, where researchers variously
define it as curtailed power [146], energy not supplied (ENS)
[62], expected energy not served (EENS) [87], or customer-
interruption hours [79].
Although these indicators share a common orientation
toward service continuity, the differences in measurement
and normalization make direct cross-study comparisons
problematic. A model that appears superior under one
formulation of ‘‘load restoration’’ may not be directly
comparable to another that evaluates performance through
avoided curtailment or reliability indices. Furthermore, due
to the absence of consensus on which sets of metrics to
use, authors often utilize different evaluation criteria to
analyze the performance of their models. These definitional
differences complicate cross-comparison between different
restoration approaches, limiting the ability of researchers
to benchmark methodologies and synthesize insights across
studies.
A related limitation is the circularity between optimization
objectives and evaluation criteria. Many studies that optimize
for maximizing load restoration or minimizing curtailment
subsequently validate their results using the same indicators.
This creates a closed evaluative loop in which solutions
are deemed effective primarily because they achieve the
specific variable they were designed to maximize. As high-
lighted in recent reviews, such practices risk overstating
the generalizability of proposed frameworks and obscure
whether alternative strategies might better support resiliency
in real-world conditions.
Finally, the adoption of composite resiliency indices or
multi-criteria evaluation is still limited, with few studies
attempting to capture resiliency in an integrated manner.
These efforts highlight the need for frameworks that jointly
account for service continuity, temporal recovery, economic
efficiency, operational feasibility, and societal impact [5],
but their limited uptake underscores a broader gap in
the literature. Overall, while restoration optimization is
30714 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
often framed as multi-objective, the evaluation practices
remain fragmented, narrowly focused, and inconsistent
across studies. This lack of standardized, multi-dimensional
metrics hinders the ability to compare methods and slows
progress toward developing restoration strategies that are
both technically sound and societally meaningful.
VI. FUTURE DIRECTIONS
To synthesize the findings of this review into actionable
guidance, this section presents a structured research roadmap
for coordinated distribution system restoration. The roadmap
organizes open challenges and research needs into five
interrelated thematic directions: (i) hybrid coordination of
restoration strategies; (ii) real-time and uncertainty-aware
restoration under imperfect information; (iii) scalability
across large, unbalanced feeders and extended restoration
horizons; (iv) evolving optimization and control paradigms,
including hybrid, distributed, and learning-based approaches;
and (v) standardized metrics and evaluation frameworks
for consistent benchmarking. Together, these themes outline
a coherent progression toward restoration frameworks that
are operationally realistic, computationally scalable, and
evaluable on common grounds.
A. EMERGING OPPORTUNITIES FOR HYBRID STRATEGY
COORDINATION
Building on the coordination challenges and research gaps
highlighted in the previous section, several promising
avenues are emerging to advance restoration practices.
Among them, hybrid coordination frameworks remain one of
the most critical yet underexplored areas. While supply-side
methods dominate the literature, efforts to align RC oper-
ations, MER, DR, and DERs in integrated designs remain
limited [130], [210].
Examples such as [55], [108], [204], and [211] illustrate
the practical gains from tighter cross-layer and strategy
orchestration. These hybrid frameworks could synchronize
physical restoration with temporary supply and flexible
demand, helping bridge early outage stages and smoothing
staged recovery. Some combinations are already closer to
current practice, such as DER–NR–MG triads, while others,
like RC-MER-DR, may represent mid-term opportunities as
mobile fleets expand and regulatory structures evolve [193],
[212]. Advancing these designs will also require more
sophisticated temporal models to reflect the dynamic nature
of field progress [114], [213]. Future research may also
explore how hydrogen-based resources and FCEV fleets
could be modeled as mobile or long-duration energy carriers
within coordinated restoration frameworks, particularly for
multi-day recovery scenarios where battery-based MERs may
be insufficient.
Methodological advances alone, however, will not be
sufficient. Hybrid designs presuppose interoperability across
Outage Management Systems (OMS), Distributed Energy
Resource Management Systems (DERMS), DR aggregators,
and Supervisory Control and Data Acquisition (SCADA)
platforms. Yet, utilities often operate these systems in silos.
Institutional enablers will be equally important, from regula-
tory incentives for demand-side participation to frameworks
for contracting mobile resources and field protocols for
synchronizing crews with MG operations. Without address-
ing these barriers, even technically robust formulations may
remain limited to proof-of-concept demonstrations.
In this regard, transactional innovations such as blockchain-
based contracting could complement institutional reforms
by providing a transparent and auditable coordination layer.
Smart contracts deployed on permissioned blockchains could
streamline the outsourcing of field tasks (e.g., pole replace-
ment, debris clearance) or temporary MER deployment,
automatically releasing payments once verifiable evidence
of completion (e.g., GPS logs, timestamped photos) is
provided. By reducing administrative latency and clarifying
accountability, blockchain-enabled workflows may help scale
complex hybrids like RC–MER–DR under high-stress condi-
tions. Still, their practical adoption will hinge on integration
with existing OMS/DERMS infrastructures, standardized
contract templates, and governance mechanisms that address
privacy, dispute resolution, and latency in contract execution.
In this sense, blockchain is less a competing strategy, and
more like a coordination substrate that can make emerging
restoration architectures operationally feasible.
B. NEED FOR REAL-TIME AND UNCERTAINTY
INTEGRATION
Restoration unfolds under deep uncertainty [60], [214], [215],
[216]. Fault locations, access conditions and travel times,
temporary DER/MER availability, and even demand patterns
evolve as events progress. Yet, as discussed previously,
many formulations remain static or ‘‘snapshot-based,’’ fixing
key decisions before inspection feedback, partial energiza-
tion, or customer behavior are known [72], [214], [217].
A shift toward adaptive optimization, rolling-horizon or
model-predictive schemes that re-plan as information arrives,
would allow RC routing, DER/MER dispatch, NR, and DR
commitments to co-evolve with field realities. Where uncer-
tainty is material and persistent, stochastic or distributionally
robust formulations can encode scenario variability in fault
extent, crew travel, or load recovery [218], yielding policies
that are less brittle than one-shot solutions [150], [170].
Real-time data streams make this shift feasible. SCADA
updates, feeder AMI readings, Autonomous Aerial Vehicle
(AAV) and mobile-crew inspections, and digital twin models
can be used to refine network states, validate damage
assessments, and detect topology changes [6]. Embedding
these feeds into optimization or agent-based coordination
layers would help bridge the gap between static planning and
dynamic field operations, promoting crews based on actual
access, re-targeting MERs as corridors open, or modulating
DR as localized constraints ease [52], [91]. In practical terms,
this argues for planning and operations in two different
stages: (i) an offline stage for stress-testing strategies under
VOLUME 14, 2026 30715
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
different scenarios; and (ii) an online stage that ingests new
telemetry and crew reports to revise set-points and routes in
near-real time.
To move beyond proof-of-concept, these approaches
should be exercised in applied testbeds, with realistic
communication latencies, noisy measurements, and partial
observability, rather than only in small case studies. Such
testbeds can surface implementation concerns (telemetry
freshness, solver warm-starts, fallback heuristics when data
are missing) and clarify when the added complexity of
uncertainty-aware, real-time coordination delivers measur-
able gains over simpler baselines.
C. SIMULATION SCALABILITY
The scalability of restoration models is a decisive factor for
their operational relevance, yet most published studies still
validate on small or medium feeders such as the IEEE 33,
69, or 123-bus systems [219]. These networks are attractive
for prototyping because of their simplicity and availability,
but their scale, balance, and load diversity fall short of utility
conditions. For instance, restoration models that co-schedule
distribution networks and electric vehicle loads are often
demonstrated on the 33- or 69-bus feeder [220], while
MG formation and mobile resource coordination studies
frequently use the 37- or 123-bus cases. Cross-infrastructure
recovery models also acknowledge simplifying device and
network models to remain tractable [116], [221], [222], [223],
underscoring why unbalanced large-scale feeders remain rare
in evaluations. Only a limited set of contributions extends
to very large feeders such as the IEEE 8500 or real utility
networks, which better capture unbalanced operation, device
heterogeneity, and complex switching patterns. Without
systematic use of such large-scale cases, it is difficult to assess
whether proposed coordination strategies remain tractable
under realistic grid conditions.
Scalability also involves the temporal dimension. Many
studies evaluate restoration as a one-off process over
short horizons, typically hours after the disruptive event.
In reality, restoration spans multi-day operations, with
sequential repairs, evolving weather, and repeated dispatch
decisions. While some studies experiment with multi-period
formulations that capture load pickup or uncertain repair
times [224], [225], the majority remain short-term and
idealized, lacking the temporal and operational realism of
actual restoration processes. Few explicitly simulate rolling
horizons that extend across multiple days [226], meaning
that cumulative resource allocation, crew fatigue, and shifting
mobile asset availability remain largely untested. Longer
horizons would also allow integration of practical constraints
such as CLPU recovery curves, staged reconnection, and
sustained uncertainty in demand or repair times.
Finally, scalability is also tied to the diversity of scenarios.
Current benchmarks are often stylized, neglecting the geo-
graphic and infrastructural differences between urban, rural,
and coastal feeders. Yet extreme events rarely impact systems
uniformly [227]: urban feeders face high density and critical
infrastructure prioritization, rural feeders involve longer
repair routes and sparse loads, and coastal systems must con-
tend with combined wind and flood hazards. Encouragingly,
some recent approaches, such as simulation-based online
decision-making policies (ODP) tested on both IEEE 123-bus
and 8500-bus feeders, show that larger systems and varied
conditions can be incorporated while maintaining tractable
run times. However, publicly available datasets that span
multiple geographies and include realistic fault and weather
profiles remain scarce. For the field to advance, restoration
research must therefore move beyond small, stylized feeders
and limited scenarios toward open, utility-scale benchmarks
that combine feeder size, temporal depth, and scenario
diversity. Such testbeds would provide a common ground for
comparing methods and help ensure that scalability claims
are credible in the context of real outage management.
D. EVOLVING OPTIMIZATION TECHNIQUES
The next stage of restoration modeling will likely move
beyond the dominance of linear formulations toward opti-
mization frameworks that are adaptive, multi-layered, and
physically grounded. While MILP has provided a solid foun-
dation for restoration studies, its limitations in representing
nonlinear system behavior and uncertainty highlight the need
for new computational paradigms [152]. The question is no
longer which formulation is used, whether it is MILP, MINLP,
or MISOCP, but how these methods can evolve to address the
spatiotemporal, stochastic, and decentralized nature of real-
world restoration.
A promising direction lies in the integration of hybrid
optimization architectures. Future models may combine exact
formulations with heuristic, metaheuristic, or decomposition-
based methods to balance rigor and scalability. For
instance, evolutionary or swarm-based optimizers can
accelerate convergence for large-scale or uncertain systems,
while physics-informed constraints preserve power-system
realism. For example, a hybrid Benders decomposition
with quantum-inspired metaheuristics was reported in
one study [52], indicating an early attempt to leverage
advanced computational techniques for large-scale restora-
tion. Advances in quantum-inspired and parallel computing
could further expand the feasible problem size, enabling near-
real-time reoptimization during evolving outage conditions.
Equally important is the transition toward distributed
and MAS optimization. As distribution systems become
increasingly populated with autonomous entities, such as
MGs, MERs, and responsive loads, centralized control
becomes less viable. MAS coordination and cooperative
game-theoretic formulations are expected to gain traction,
offering scalable frameworks for distributed decision-making
with limited communication. [27], [76] highlight the potential
of MAS and cooperative optimization schemes to manage
complex, multi-layer restoration problems in near real time.
These architectures could underpin future restoration control
30716 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
FIGURE 9. Metric evaluation framework for future research.
layers, where local agents interact to achieve system-level
resiliency objectives.
Finally, there is increasing attention to the use of
data-driven and learning-based methods to enhance adapt-
ability under uncertainty. Reinforcement learning and other
AI-driven approaches are being explored as a way to
dynamically update restoration decisions in response to
evolving system states and incomplete information [33].
While such methods currently remain in exploratory stages,
they offer the potential to complement mathematical opti-
mization by embedding adaptive, experience-based decision-
making within restoration frameworks. Their integration with
physics-informed models and hybrid solvers may represent
a promising pathway for addressing the scalability and
uncertainty challenges that limit traditional optimization
techniques.
In summary, future research should shift from static,
formulation-specific approaches toward dynamic, hybrid,
and intelligent optimization ecosystems. Such frameworks
would integrate mathematical precision with data-driven
adaptability and decentralized coordination, bridging the gap
between theoretical modeling and the operational complexity
of post-disaster grid restoration.
E. METRICS AND EVALUATION FRAMEWORKS
Evaluating restoration approaches on consistent terms
remains a foundational need [1], [5], [31]. The lack of
standardized and multidimensional evaluation practices iden-
tified in this research underscores the need for a systematic
framework to assess restoration performance on consis-
tent grounds. Future research should focus on developing
integrated evaluation architectures capable of capturing not
only restoration effectiveness but also temporal dynamics,
operational feasibility, and resiliency under uncertainty.
Rather than reporting isolated indicators such as energy
restored or cost, comprehensive assessments should combine
multiple dimensions, such as time-weighted unserved energy,
recovery trajectory, switching complexity, crew resource
use, and demand-side responsiveness, into coherent com-
posite metrics. Such frameworks would enable transparent
comparisons between conventional supply-centric methods
and emerging hybrid or uncertainty-aware formulations.
An example of what such a framework could look like is
depicted in Fig 9.
A key step toward comparability is the creation of
standardized benchmark environments that pair open-access
datasets with reference feeders and scenario libraries. These
could include predefined baselines and ablation tests to
reveal the source of performance gains. Establishing such
repositories could parallel efforts seen in other computational
fields, allowing the restoration community to transition from
case-specific demonstrations to reproducible, cross-validated
evidence.
Equally important is the adoption of normalized reporting
protocols. Each study should disclose computational Key
Performance Indicators (KPIs), solver configurations, and
time budgets alongside restoration outcomes. Moreover,
reporting uncertainty ranges and sensitivity analyses should
become standard practice, making the robustness of pro-
posed methods explicit. These steps would help distinguish
methodological sophistication from actual resiliency impact,
preventing circular validation between optimization objec-
tives and evaluation criteria.
Finally, future evaluation frameworks should embrace
resiliency-oriented composite indices that integrate physical,
operational, and socio-economic perspectives. By quantify-
ing not only service restoration but also adaptability, cost
efficiency, and system operability over time, such indices
could connect technical performance to real-world value.
Developing and validating these composite measures across
standardized benchmarks would provide the foundation
for a shared evaluation culture, one that turns today’s
heterogeneous case studies into cumulative, comparable, and
practically meaningful insights.
VII. CONCLUSION
This systematic review analyzed 193 studies published
between 2020 and 2025 on coordinated restoration strategies
for power distribution grids. By classifying research accord-
ing to the six core strategies and by evaluating modeling
practices, practicality of implementation, and scalability, the
review provided a structured assessment of the state of the art
in distribution restoration research.
The findings reveal a clear imbalance in emphasis.
NR, MG formation, and DERs dominate the literature,
supported by mature optimization frameworks and extensive
validation on benchmark feeders. In contrast, demand-
side and field-level strategies, though widely acknowl-
edged, are often simplified or treated as peripheral com-
ponents. Similarly, most studies adopt small, idealized
test networks and assume perfect information, with lim-
ited treatment of fault location, uncertainty, or multi-day
operations. Large-scale feeders, realistic scenario diversity,
and iterative restoration cycles remain rare in published
evaluations.
These patterns underscore the gap between methodolog-
ical innovation and operational adoption. Without rigorous
validation on utility-scale feeders, integration of diverse
infrastructure domains, and attention to time-to-decision,
many of the proposed methods remain difficult to translate
VOLUME 14, 2026 30717
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
into practice. At the same time, encouraging trends are
visible: the increasing use of cross-disciplinary methods from
operations research, computer science, and cyber-physical
systems, early demonstrations of online decision-making
policies on large feeders, and emerging attention to coordi-
nation across mobile resources, RCs, and distributed demand
flexibility.
Future research should prioritize three directions. First,
the development of open, utility-scale benchmark cases with
fault, weather, and multi-day scenarios would provide a com-
mon foundation for comparability and scalability assessment.
Second, closer integration of demand-side and field logistics
into optimization frameworks is needed to reflect the realities
of restoration operations. Third, interdisciplinary approaches
that blend optimization, learning, and cyber-physical experi-
mentation hold promise to bridge the gap between conceptual
modeling and deployment-ready tools. Finally, future sys-
tematic reviews could further extend this work by explicitly
stratifying coordinated restoration strategies by geographic
region, regulatory environment, and grid topology, enabling
comparative assessment of how coordination priorities and
implementation practices vary across different infrastructure
contexts.
Overall, the review highlights both the progress achieved
and the challenges that remain. While the literature on
distribution system restoration has expanded rapidly in recent
years, its impact will depend on the community’s ability to
move from stylized demonstrations toward scalable, realistic,
and coordinated approaches that align with the operational
needs of modern power systems.
REFERENCES
[1] S. Paul, A. Poudyal, S. Poudel, A. Dubey, and Z. Wang, ‘‘Resilience
assessment and planning in power distribution systems: Past and future
considerations,’’ Renew. Sustain. Energy Rev., vol. 189, Jan. 2024,
Art. no. 113991.
[2] M. Waseem and S. D. Manshadi, ‘‘Electricity grid resilience amid various
natural disasters: Challenges and solutions,’’ Electr. J., vol. 33, no. 10,
Dec. 2020, Art. no. 106864.
[3] B. V. Venkatasubramanian and M. Panteli, ‘‘Power system resilience
during 2001–2022: A bibliometric and correlation analysis,’’ Renew.
Sustain. Energy Rev., vol. 188, Dec. 2023, Art. no. 113862.
[4] Q. Shi, W. Liu, B. Zeng, H. Hui, and F. Li, ‘‘Enhancing distribution system
resilience against extreme weather events: Concept review, algorithm
summary, and future vision,’’ Int. J. Electr. Power Energy Syst., vol. 138,
Jun. 2022, Art. no. 107860.
[5] S. Ahmadi, Y. Saboohi, and A. Vakili, ‘‘Frameworks, quantitative
indicators, characters, and modeling approaches to analysis of energy
system resilience: A review,’’ Renew. Sustain. Energy Rev., vol. 144,
Jul. 2021, Art. no. 110988.
[6] D. Fan, Y. Ren, Q. Feng, Y. Liu, Z. Wang, and J. Lin, ‘‘Restoration
of smart grids: Current status, challenges, and opportunities,’’ Renew.
Sustain. Energy Rev., vol. 143, Jun. 2021, Art. no. 110909.
[7] I. P. O. C. Change, ‘‘Weather and climate extreme events in a
changing climate,’’ in Climate Change 2021: The Physical Science Basis.
Cambridge, U.K.: Cambridge Univ. Press, 2023, pp. 1513–1766.
[8] M. Mahzarnia, M. P. Moghaddam, P. T. Baboli, and P. Siano, ‘‘A review of
the measures to enhance power systems resilience,’’ IEEE Syst. J., vol. 14,
no. 3, pp. 4059–4070, Sep. 2020.
[9] A. H. Alobaidi, S. S. Fazlhashemi, M. Khodayar, J. Wang, and M.
E. Khodayar, ‘‘Distribution service restoration with renewable energy
sources: A review,’’ IEEE Trans. Sustain. Energy, vol. 14, no. 2,
pp. 1151–1168, Apr. 2023.
[10] F. Shen, Q. Wu, and Y. Xue, ‘‘Review of service restoration for
distribution networks,’’ J. Modern Power Syst. Clean Energy, vol. 8, no. 1,
pp. 1–14, Jan. 2020.
[11] Q. Shi, F. Li, J. Dong, M. Olama, X. Wang, C. Winstead, and T. Kuruganti,
‘‘Co-optimization of repairs and dynamic network reconfiguration
for improved distribution system resilience,’’ Appl. Energy, vol. 318,
Jul. 2022, Art. no. 119245.
[12] J. Liu, C. Qin, and Y. Yu, ‘‘A comprehensive resilience-oriented FLISR
method for distribution systems,’’ IEEE Trans. Smart Grid, vol. 12, no. 3,
pp. 2136–2152, May 2021.
[13] M. A. Igder, X. Liang, and M. Mitolo, ‘‘Service restoration through
microgrid formation in distribution networks: A review,’’ IEEE Access,
vol. 10, pp. 46618–46632, 2022.
[14] M. J. Bordbari and F. Nasiri, ‘‘Networked microgrids: A review on
configuration, operation, and control strategies,’’ Energies, vol. 17, no. 3,
p. 715, Feb. 2024.
[15] J. Dugan, S. Mohagheghi, and B. Kroposki, ‘‘Application of mobile
energy storage for enhancing power grid resilience: A review,’’ Energies,
vol. 14, no. 20, p. 6476, Oct. 2021.
[16] M. Nazemi, P. Dehghanian, X. Lu, and C. Chen, ‘‘Uncertainty-aware
deployment of mobile energy storage systems for distribution grid
resilience,’’ IEEE Trans. Smart Grid, vol. 12, no. 4, pp. 3200–3214,
Jul. 2021.
[17] H. Wan, W. Liu, S. Zhang, D. Qie, Q. Shi, and R. Cheng, ‘‘Pre-disaster
allocation and post-disaster dispatch strategies of power emergency
resources for resilience enhancement of distribution networks,’’ Electric
Power Syst. Res., vol. 238, Jan. 2025, Art. no. 111038.
[18] Y. Bian, C. Chen, Y. Huang, Z. Bie, and J. P. S. Catalão, ‘‘Service
restoration for resilient distribution systems coordinated with damage
assessment,’’ IEEE Trans. Power Syst., vol. 37, no. 5, pp. 3792–3804,
Sep. 2022.
[19] K. Pang, C. Wang, N. D. Hatziargyriou, and F. Wen, ‘‘Dynamic
restoration of active distribution networks by coordinated repair crew
dispatch and cold load pickup,’’ IEEE Trans. Power Syst., vol. 39, no. 2,
pp. 4699–4713, Mar. 2024.
[20] G. Wang, X. Lei, H. Wu, K. Sun, L. Wang, Y. Ding, and C. Wang,
‘‘A comprehensive network restoration model for active distribu-
tion network considering forecast uncertainty,’’ IEEE Access, vol. 9,
pp. 130997–131005, 2021.
[21] J. M. Home-Ortiz, O. D. Melgar-Dominguez, M. S. Javadi, M. B. Gough,
J. R. S. Mantovani, and J. P. S. Catalão, ‘‘A strategy to enhance the
distribution systems recoverability via the simultaneous coordination of
planning actions and operational resources,’’ Int. J. Electr. Power Energy
Syst., vol. 147, May 2023, Art. no. 108863.
[22] R. Zhao, J. Lu, Y. Chen, Y. Gao, M. Li, C. Wei, and J. Li, ‘‘Active
support strategies for power supply in extreme scenarios with synergies
between idle and emergency resources in the city,’’ Energies, vol. 18,
no. 8, p. 1940, Apr. 2025.
[23] K. Ma, J. Yang, and P. Liu, ‘‘Relaying-assisted communications for
demand response in smart grid: Cost modeling, game strategies, and
algorithms,’’ IEEE J. Sel. Areas Commun., vol. 38, no. 1, pp. 48–60,
Jan. 2020.
[24] G. Cavone, R. Carli, and M. Dotoli, ‘‘Decision and control approaches
for enhancing the resilience of distribution networks: A survey,’’ IFAC-
PapersOnLine, vol. 55, no. 40, pp. 271–276, 2022.
[25] C. Wang, P. Ju, F. Wu, X. Pan, and Z. Wang, ‘‘A systematic
review on power system resilience from the perspective of generation,
network, and load,’’ Renew. Sustain. Energy Rev., vol. 167, Oct. 2022,
Art. no. 112567.
[26] X. Liang, M. A. Saaklayen, M. A. Igder, S. M. R. H. Shawon, S. O. Faried,
and M. Janbakhsh, ‘‘Planning and service restoration through microgrid
formation and soft open points for distribution network modernization:
A review,’’ IEEE Trans. Ind. Appl., vol. 58, no. 2, pp. 1843–1857,
Mar. 2022.
[27] B. Chen, J. Wang, X. Lu, C. Chen, and S. Zhao, ‘‘Networked microgrids
for grid resilience, robustness, and efficiency: A review,’’ IEEE Trans.
Smart Grid, vol. 12, no. 1, pp. 18–32, Jan. 2021.
[28] S. A. Arefifar, M. S. Alam, and A. Hamadi, ‘‘A review on self-healing
in modern power distribution systems,’’ J. Modern Power Syst. Clean
Energy, vol. 11, no. 4, pp. 1719–1733, 2023.
[29] M. Spiegel, E. Veith, and T. Strasser, ‘‘The spectrum of proactive, resilient
multi-microgrid scheduling: A systematic literature review,’’ Energies,
vol. 13, no. 17, p. 4543, Sep. 2020.
30718 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
[30] K. Liang, H. Wang, D. Pozo, and V. Terzija, ‘‘Power system restoration
with large renewable penetration: State-of-the-art and future trends,’’ Int.
J. Electr. Power Energy Syst., vol. 155, Jan. 2024, Art. no. 109494.
[31] J.-H. Lin and Y.-K. Wu, ‘‘Review of power system resilience concept,
assessment, and enhancement measures,’’ Appl. Sci., vol. 14, no. 4,
p. 1428, Feb. 2024.
[32] E. Ciapessoni, D. Cirio, A. Pitto, and M. Sforna, ‘‘Quantification of the
benefits for power system of resilience boosting measures,’’ Appl. Sci.,
vol. 10, no. 16, p. 5402, Aug. 2020.
[33] M. Gautam, ‘‘Deep reinforcement learning for resilient power and energy
systems: Progress, prospects, and future avenues,’’ Electricity, vol. 4,
no. 4, pp. 336–380, Dec. 2023.
[34] I. B. Sperstad, M. Z. Degefa, and G. Kjølle, ‘‘The impact of flexible
resources in distribution systems on the security of electricity supply:
A literature review,’’ Electric Power Syst. Res., vol. 188, Nov. 2020,
Art. no. 106532.
[35] X. Ma, H. Zhou, and Z. Li, ‘‘On the resilience of modern power systems:
A complex network perspective,’’ Renew. Sustain. Energy Rev., vol. 152,
Dec. 2021, Art. no. 111646.
[36] A. E. Labrador Rivas and T. Abrão, ‘‘Faults in smart grid systems:
Monitoring, detection and classification,’’ Electric Power Syst. Res.,
vol. 189, Dec. 2020, Art. no. 106602.
[37] R. A. Pardo-Martínez, J. M. López-Lezama, and N. Muñoz-Galeano,
‘‘Optimal generation start-up methodology for power system restora-
tion considering conventional and non-conventional renewable energy
sources,’’ Appl. Sci., vol. 11, no. 17, p. 8246, Sep. 2021.
[38] L. Fu, B. Liu, K. Meng, and Z. Y. Dong, ‘‘Optimal restoration of
an unbalanced distribution system into multiple microgrids considering
three-phase demand-side management,’’ IEEE Trans. Power Syst.,
vol. 36, no. 2, pp. 1350–1361, Mar. 2021.
[39] H. Hajizadeh, M. Davarpanah, and M. Abedini, ‘‘Service restoration
framework for distribution networks incorporating switching crew
routing,’’ IET Gener., Transmiss. Distrib., vol. 16, no. 10, pp. 2074–2085,
May 2022.
[40] Y. Zhao, J. Lin, Y. Song, and Y. Xu, ‘‘A hierarchical strategy for restorative
self-healing of hydrogen-penetrated distribution systems considering
energy sharing via mobile resources,’’ IEEE Trans. Power Syst., vol. 38,
no. 2, pp. 1388–1404, Mar. 2023.
[41] Z. Yang, P. Dehghanian, and M. Nazemi, ‘‘Seismic-resilient electric
power distribution systems: Harnessing the mobility of power sources,’’
IEEE Trans. Ind. Appl., vol. 56, no. 3, pp. 2304–2313, May 2020.
[42] S. R. Osman, B. E. Sedhom, and S. S. Kaddah, ‘‘Optimal resilient
microgrids formation based on darts game theory approach and
emergency demand response program for cyber-physical distribution
networks considering natural disasters,’’ Process Saf. Environ. Protection,
vol. 173, pp. 893–921, May 2023.
[43] C. Qin, L. Jia, S. Bajagain, S. Pannala, A. K. Srivastava, and A. Dubey,
‘‘An integrated situational awareness tool for resilience-driven restoration
with sustainable energy resources,’’ IEEE Trans. Sustain. Energy, vol. 14,
no. 2, pp. 1099–1111, Apr. 2023.
[44] R. Randles and A. Finnegan, ‘‘Guidelines for writing a systematic
review,’’ Nurse Educ. Today, vol. 125, Jun. 2023, Art. no. 105803.
[45] A. Alquraidi and M. Awad, ‘‘Physical asset management for criti-
cal utilities—A systematic literature review,’’ IEEE Access, vol. 12,
pp. 90644–90659, 2024.
[46] H. Lakhal, M. Zegrari, and A. Bahnasse, ‘‘Next-generation smart grid
cybersecurity: A systematic review of OT cyber threats, AI-driven
defense, cyber deception techniques, and emerging security strategies,’’
IEEE Access, vol. 13, pp. 181519–181552, 2025.
[47] M. J. Page et al., ‘‘The prisma 2020 statement: An updated guideline for
reporting systematic reviews,’’ bmj, vol. 372, pp. 1–9, Mar. 2021.
[48] T. Zhao, B. Chen, S. Zhao, J. Wang, and X. Lu, ‘‘A flexible
operation of distributed generation in distribution networks with dynamic
boundaries,’’ IEEE Trans. Power Syst., vol. 35, no. 5, pp. 4127–4130,
Sep. 2020.
[49] Y. Du, H. Tu, X. Lu, J. Wang, and S. Lukic, ‘‘Black-start and
service restoration in resilient distribution systems with dynamic
microgrids,’’ IEEE J. Emerg. Sel. Topics Power Electron., vol. 10, no. 4,
pp. 3975–3986, Aug. 2022.
[50] A. Serrano-Fontova, Z. Liao, H. Li, and C. Booth, ‘‘A novel resilience
assessment for active distribution networks including a DER voltage
regulation scheme considering windstorms,’’ Int. J. Electr. Power Energy
Syst., vol. 153, Nov. 2023, Art. no. 109310.
[51] A. Arif, Z. Wang, C. Chen, and J. Wang, ‘‘Repair and resource scheduling
in unbalanced distribution systems using neighborhood search,’’ IEEE
Trans. Smart Grid, vol. 11, no. 1, pp. 673–685, Jan. 2020.
[52] A. S. Kahnamouei and S. Lotfifard, ‘‘Enhancing resilience of distribution
networks by coordinating microgrids and demand response programs
in service restoration,’’ IEEE Syst. J., vol. 16, no. 2, pp. 3048–3059,
Jun. 2022.
[53] G. Xu and Z. Guo, ‘‘Resilience enhancement of distribution
networks based on demand response under extreme scenarios,’’
IET Renew. Power Gener., vol. 18, no. 1, pp. 48–59,
Jan. 2024.
[54] Z. Shi, Y. Xu, D. Xie, S. Xie, and A. M. Y. M. Ghias, ‘‘Optimal
coordination of transportable power sources and repair crews for service
restoration of distribution networks considering uncertainty of traffic
congestion,’’ J. Modern Power Syst. Clean Energy, vol. 12, no. 1,
pp. 189–201, 2024.
[55] T. Ding, Z. Wang, W. Jia, B. Chen, C. Chen, and M. Shahideh-
pour, ‘‘Multiperiod distribution system restoration with routing repair
crews, mobile electric vehicles, and soft-open-point networked micro-
grids,’’ IEEE Trans. Smart Grid, vol. 11, no. 6, pp. 4795–4808,
Nov. 2020.
[56] C. Yin, X. Wu, Y. Fan, W. He, and X. Wang, ‘‘Multi-overlapping disaster
rolling recovery of unbalanced distribution systems collaborated with
repair crews and mobile power sources,’’ Sustain. Energy, Grids Netw.,
vol. 39, Sep. 2024, Art. no. 101508.
[57] S. Hanif, M. Mukherjee, S. Poudel, M. G. Yu, R. A. Jinsiwale,
T. D. Hardy, and H. M. Reeve, ‘‘Analyzing at-scale distribution grid
response to extreme temperatures,’’ Appl. Energy, vol. 337, May 2023,
Art. no. 120886.
[58] O. Bassey and K. L. Butler-Purry, ‘‘Islanded microgrid restoration studies
with graph-based analysis,’’ Energies, vol. 15, no. 19, p. 6979, Sep. 2022.
[59] R. Sadnan, S. Poudel, A. Dubey, and K. P. Schneider, ‘‘Layered
coordination architecture for resilient restoration of power distribution
systems,’’ IEEE Trans. Ind. Informat., vol. 19, no. 4, pp. 6069–6080,
Apr. 2023.
[60] S. Konar and A. K. Srivastava, ‘‘MPC-based black start and restoration
for resilient DER-rich electric distribution system,’’ IEEE Access, vol. 11,
pp. 69177–69189, 2023.
[61] Q. Chen, K. Sanaullah, A. Tahir, M. Hussain, A. R. Meer, and M. Xia,
‘‘Adaptive islanding strategy of sustainable distribution system for
post-restoration failures,’’ CSEE J. Power Energy Syst., vol. 9, no. 4,
pp. 1517–1531, 2022.
[62] C. E. C. Carrion, W. R. Faria, L. H. Macedo, R. Romero, and
B. R. Pereira, ‘‘Dynamic service restoration of distribution networks
with volt-var devices, distributed energy resources, and energy storage
systems,’’ IEEE Trans. Sustain. Energy, vol. 15, no. 2, pp. 903–919,
Apr. 2024.
[63] W. Li, Y. Deng, M. Zhang, J. Li, S. Chen, and S. Zhang, ‘‘Integrated
multistage self-healing in smart distribution grids using decentralized
multiagent,’’ IEEE Access, vol. 9, pp. 159081–159092, 2021.
[64] M. A. Saaklayen, X. Liang, S. O. Faried, L. Martirano, and
P. E. Sutherland, ‘‘Soft open point-based service restoration
coordinated with distributed generation in distribution networks,’’
IEEE Trans. Ind. Appl., vol. 60, no. 2, pp. 2554–2566,
Mar. 2024.
[65] W. Li, Y. Li, C. Chen, Y. Tan, Y. Cao, M. Zhang, Y. Peng, and
S. Chen, ‘‘A full decentralized multi-agent service restoration for
distribution network with DGs,’’ IEEE Trans. Smart Grid, vol. 11, no. 2,
pp. 1100–1111, Mar. 2020.
[66] S. Poudel, A. Dubey, and K. P. Schneider, ‘‘A generalized framework for
service restoration in a resilient power distribution system,’’ IEEE Syst.
J., vol. 16, no. 1, pp. 252–263, Mar. 2022.
[67] J. Dong, L. Zhu, Q. Dong, P. Kritprajun, Y. Liu, Y. Liu, L. M. Tol-
bert, J. C. Hambrick, Y. S. Xue, T. B. Ollis, B. P. Bhattarai, K.
P. Schneider, and S. Laval, ‘‘Integrating transactive energy into
reliability evaluation for a self-healing distribution system with micro-
grid,’’ IEEE Trans. Sustain. Energy, vol. 13, no. 1, pp. 122–134,
Jan. 2022.
[68] J. Liu, C. Qin, and Y. Yu, ‘‘Enhancing distribution system resilience
with proactive islanding and RCS-based fast fault isolation and service
restoration,’’ IEEE Trans. Smart Grid, vol. 11, no. 3, pp. 2381–2395,
May 2020.
VOLUME 14, 2026 30719
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
[69] K. Sandhya, T. Ghose, D. Kumar, and K. Chatterjee, ‘‘PN inference
based autonomous sequential restoration of distribution system under
natural disaster,’’ IEEE Syst. J., vol. 14, no. 4, pp. 5160–5171,
Dec. 2020.
[70] S. Lei, C. Chen, Y. Song, and Y. Hou, ‘‘Radiality constraints for resilient
reconfiguration of distribution systems: Formulation and application
to microgrid formation,’’ IEEE Trans. Smart Grid, vol. 11, no. 5,
pp. 3944–3956, Sep. 2020.
[71] T. Zhao, J. Wang, and X. Lu, ‘‘An MPC-aided resilient operation of multi-
microgrids with dynamic boundaries,’’ IEEE Trans. Smart Grid, vol. 12,
no. 3, pp. 2125–2135, May 2021.
[72] W. Liu and F. Ding, ‘‘Hierarchical distribution system
adaptive restoration with diverse distributed energy resources,’’
IEEE Trans. Sustain. Energy, vol. 12, no. 2, pp. 1347–1359,
Apr. 2021.
[73] M. H. Yeganehkia, M. M. Rezaei, M. Abedi, and M. Dowlatshahi,
‘‘Presenting a new IGDT-based scheme for risk-based developing
of distribution system restoration using online islanding
method,’’ Sustain. Energy, Grids Netw., vol. 34, Jun. 2023,
Art. no. 101014.
[74] M. A. Gilani, R. Dashti, M. Ghasemi, M. H. Amirioun, and M.
Shafie-Khah, ‘‘A microgrid formation-based restoration model for
resilient distribution systems using distributed energy resources and
demand response programs,’’ Sustain. Cities Soc., vol. 83, Aug. 2022,
Art. no. 103975.
[75] A. Quteishat, M. A. Younis, and A. Safari, ‘‘Stochastic restoration of
distribution networks with high penetration of solar PV systems through
a generic switching order mechanism,’’ Electr. Power Syst. Res., vol. 223,
Oct. 2023, Art. no. 109537.
[76] J. Xu, Z. Wu, Q. Wu, Q. Hu, and T. Zhang, ‘‘A robust restoration decision-
making strategy for unbalanced distribution networks considering the
uncertainty of photovoltage generators,’’ Int. J. Electr. Power Energy
Syst., vol. 141, Oct. 2022, Art. no. 108202.
[77] S. Noludwe and K. A. Folly, ‘‘Using microgrids for critical load
restoration in distribution systems,’’ IFAC-PapersOnLine, vol. 53, no. 2,
pp. 12894–12899, 2020.
[78] S. Cai, Y. Xie, Q. Wu, and Z. Xiang, ‘‘Robust MPC-based microgrid
scheduling for resilience enhancement of distribution system,’’ Int. J.
Electr. Power Energy Syst., vol. 121, Oct. 2020, Art. no. 106068.
[79] I. G. Guimarães, D. P. Bernardon, V. J. Garcia, M. Schmitz, and
L. L. Pfitscher, ‘‘A decomposition heuristic algorithm for dynamic
reconfiguration after contingency situations in distribution systems
considering island operations,’’ Electric Power Syst. Res., vol. 192,
Mar. 2021, Art. no. 106969.
[80] Y. Guo, K. Liao, J. Yang, and Z. He, ‘‘Service restoration for resilient
distribution system with coordination of battery swapping stations and
distributed generations,’’ IET Renew. Power Gener., vol. 17, no. 4,
pp. 814–828, Mar. 2023.
[81] R. Zhao, Y. Tan, J. Lu, W. Guo, and H. Du, ‘‘A resilient self-healing
approach for active distribution networks considering dynamic microgrid
formation,’’ Energy Sci. Eng., vol. 12, no. 1, pp. 230–248, Jan. 2024.
[82] T. Wu, J. Wang, X. Lu, and Y. Du, ‘‘AC/DC hybrid distribution network
reconfiguration with microgrid formation using multi-agent soft actor-
critic,’’ Appl. Energy, vol. 307, Feb. 2022, Art. no. 118189.
[83] H. Saboori and Y. Heshmati, ‘‘Novel load partitioning and prioritization
for distribution restoration with storage integrated-soft open point and
energy-constrained resources,’’ Electric Power Syst. Res., vol. 214,
Jan. 2023, Art. no. 108947.
[84] J. Wen, X. Qu, L. Jiang, and S. Lin, ‘‘A hierarchical restoration
mechanism for distribution networks considering multiple faults,’’ Math.
Problems Eng., vol. 2022, pp. 1–17, Jan. 2022.
[85] S. Poudel and A. Dubey, ‘‘A two-stage service restoration method for
electric power distribution systems,’’ IET Smart Grid, vol. 4, no. 5,
pp. 500–521, Oct. 2021.
[86] H. Keshavarz Ziarani, S. H. Hosseinian, and A. Fakharian, ‘‘Providing a
new multiobjective two-layer approach for developing service restoration
of a smart distribution system by islanding of faulty area,’’ Int. Trans.
Electr. Energy Syst., vol. 2024, pp. 1–14, Jan. 2024.
[87] Q. Shi, F. Li, M. Olama, J. Dong, Y. Xue, M. Starke, W. Feng,
C. Winstead, and T. Kuruganti, ‘‘Post-extreme-event restoration using
linear topological constraints and DER scheduling to enhance distribution
system resilience,’’ Int. J. Electr. Power Energy Syst., vol. 131, Oct. 2021,
Art. no. 107029.
[88] J. Najafi, A. Peiravi, A. Anvari-Moghaddam, and J. M. Guerrero, ‘‘An
efficient interactive framework for improving resilience of power-water
distribution systems with multiple privately-owned microgrids,’’ Int. J.
Electr. Power Energy Syst., vol. 116, Mar. 2020, Art. no. 105550.
[89] M. A. Gilani, A. Kazemi, and M. Ghasemi, ‘‘Distribution system
resilience enhancement by microgrid formation considering distributed
energy resources,’’ Energy, vol. 191, Jan. 2020, Art. no. 116442.
[90] I. I. Picioroaga, A. M. Tudose, D. O. Sidea, and C. Bulac, ‘‘Supply
restoration in active distribution networks based on soft open points
with embedded DC microgrids,’’ Mathematics, vol. 10, no. 2, p. 211,
Jan. 2022.
[91] Y. Chen, M. Olama, M. F. Ferrari, G. Liu, Q. Shi, A. Sundararajan,
B. Park, A. A. Massol-Deya, and T. B. Ollis, ‘‘Optimal network reconfig-
uration and scheduling with hardware-in-the-loop validation for improved
microgrid resilience,’’ IEEE Access, vol. 13, pp. 8042–8059, 2025.
[92] W. Ahmad, B. Shah, T. Hussain, S. Ei-Sappagh, and F. Ali, ‘‘An expert
system-based restoration method for energy services,’’ Sustain. Energy,
Grids Netw., vol. 38, Jun. 2024, Art. no. 101302.
[93] X. Guo, W. Guo, X. Jiang, W. Wang, and J. Zhu, ‘‘Recovery strategy of
distribution network based on power supply capability assessment of local
area configured with energy gateway,’’ Energies, vol. 18, no. 9, p. 2215,
Apr. 2025.
[94] E. L. Campoverde, S. P. Torres, D. Ochoa-Correa, and J. S. Giraldo,
‘‘Service restoration in distribution systems considering priority cus-
tomers and microgrids,’’ Electric Power Syst. Res., vol. 237, Dec. 2024,
Art. no. 110988.
[95] H. Momen and S. Jadid, ‘‘A novel microgrid formation strategy for
resilience enhancement considering energy storage systems based on
deep reinforcement learning,’’ J. Energy Storage, vol. 100, Oct. 2024,
Art. no. 113565.
[96] D. Mohammad Zaheri, S. Nazerian Salmani, F. Shahnia, H. Wang, and
X. Su, ‘‘A two-stage hybrid stochastic–robust coordination of combined
energy management and self-healing in smart distribution networks
incorporating multiple microgrids,’’ Energies, vol. 17, no. 17, p. 4281,
Aug. 2024.
[97] K. Sun, J. Liu, C. Qin, and X. Chen, ‘‘A method for optimal allocation
of distribution network resources considering power–communication
network coupling,’’ Energies, vol. 18, no. 3, p. 644, Jan. 2025.
[98] Z. Ye, C. Chen, B. Chen, and K. Wu, ‘‘Resilient service restoration
for unbalanced distribution systems with distributed energy resources by
leveraging mobile generators,’’ IEEE Trans. Ind. Informat., vol. 17, no. 2,
pp. 1386–1396, Feb. 2021.
[99] Z. Wang, T. Ding, W. Jia, C. Mu, C. Huang, and J. P. S. Catalão,
‘‘Multi-period restoration model for integrated power-hydrogen systems
considering transportation states,’’ IEEE Trans. Ind. Appl., vol. 58, no. 2,
pp. 2694–2706, Mar. 2022.
[100] B. Taheri, A. Safdarian, M. Moeini-Aghtaie, and M. Lehtonen,
‘‘Distribution system resilience enhancement via mobile emergency
generators,’’ IEEE Trans. Power Del., vol. 36, no. 4, pp. 2308–2319,
Aug. 2021.
[101] H. Wu, Y. Xie, Y. Xu, Q. Wu, C. Yu, and J. Sun, ‘‘Resilient scheduling
of MESSs and RCs for distribution system restoration considering
the forced cut-off of wind power,’’ Energy, vol. 244, Apr. 2022,
Art. no. 123081.
[102] L. Zhang, S. Yu, B. Zhang, G. Li, Y. Cai, and W. Tang, ‘‘Outage
management of hybrid AC/DC distribution systems: Co-optimize service
restoration with repair crew and mobile energy storage system dispatch,’’
Appl. Energy, vol. 335, Apr. 2023, Art. no. 120422.
[103] H. Wu, Y. Xie, Y. Xu, Q. Wu, C. Yu, and J. Sun, ‘‘Robust coordination
of repair and dispatch resources for post-disaster service restoration of
the distribution system,’’ Int. J. Electr. Power Energy Syst., vol. 136,
Mar. 2022, Art. no. 107611.
[104] S. Sun, G. Li, Q. Yang, and Z. Bie, ‘‘Co-optimize recovery modeling
for transportation and power network with multi-type mobile resources
dispatching,’’ Appl. Energy, vol. 366, Jul. 2024, Art. no. 123074.
[105] Y. Zeng, C. Qin, J. Liu, and X. Xu, ‘‘Coordinating multiple resources for
enhancing distribution system resilience against extreme weather events
considering multi-stage coupling,’’ Int. J. Electr. Power Energy Syst.,
vol. 138, Jun. 2022, Art. no. 107901.
[106] C. Qin, J. Lu, Y. Zeng, J. Liu, G. Wu, and H. Chen, ‘‘Optimal two-
stage dispatch method of distribution network emergency resources
under extreme weather disasters,’’ Sustain. Energy, Grids Netw., vol. 38,
Jun. 2024, Art. no. 101321.
30720 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
[107] Q. Shi, H. Wan, W. Liu, H. Han, Z. Wang, and F. Li, ‘‘Preventive
allocation and post-disaster cooperative dispatch of emergency mobile
resources for improved distribution system resilience,’’ Int. J. Electr.
Power Energy Syst., vol. 152, Oct. 2023, Art. no. 109238.
[108] R. Abshirini, M. Najafi, and N. M. Pirkolachahi, ‘‘A robust optimization
approach for resiliency improvement in power distribution system,’’ IET
Gener., Transmiss. Distrib., vol. 18, no. 5, pp. 963–982, Mar. 2024.
[109] G. Liu, R. Cheng, W. Liu, Q. Shi, and Z. Wang, ‘‘Enhancing resilience
of urban electric-road-metro interdependent network considering elec-
tric bus scheduling,’’ IEEE Trans. Sustain. Energy, vol. 16, no. 1,
pp. 654–672, Jan. 2025.
[110] S. Sharma and Q. Li, ‘‘Super-node approximation with convex hulls
relaxation for distribution system restoration using ERRs,’’ IEEE Access,
vol. 12, pp. 85061–85071, 2024.
[111] R. Xu, C. Zhang, D. Zhang, Z. Y. Dong, and C. Yip, ‘‘Adaptive robust
load restoration via coordinating distribution network reconfiguration
and mobile energy storage,’’ IEEE Trans. Smart Grid, vol. 15, no. 6,
pp. 5485–5499, Nov. 2024.
[112] M. Li, W. Wei, Y. Xu, Y. Wang, and S. Shi, ‘‘Distribution network
restoration with mobile resources dispatch: A simulation-based online
dynamic programming approach,’’ Int. J. Electr. Power Energy Syst.,
vol. 168, Jul. 2025, Art. no. 110667.
[113] Y. Lu and N. Liu, ‘‘A cyber-physical restoration method of distribution
system considering the impact of restoration sequence for cyber system,’’
Int. J. Electr. Power Energy Syst., vol. 162, Nov. 2024, Art. no. 110281.
[114] L. Souto, A. Parisio, and P. C. Taylor, ‘‘MPC-based framework
incorporating pre-disaster and post-disaster actions and transportation
network constraints for weather-resilient power distribution networks,’’
Appl. Energy, vol. 362, May 2024, Art. no. 123013.
[115] H. Wu, Y. Xie, G. Deconinck, C. Yu, K. Hou, J. Sun, and H. Jia,
‘‘Distributed coordinated restoration of transmission and distribution
systems with repair crews and mobile emergency generators,’’ IEEE
Trans. Power Syst., vol. 40, no. 1, pp. 4–17, Jan. 2025.
[116] L. Yang, X. Cui, and Y. Qin, ‘‘Emergency power supply scheme and
fault repair strategy for distribution networks considering electric -
traffic synergy,’’ Sustain. Energy, Grids Netw., vol. 40, Dec. 2024,
Art. no. 101575.
[117] L. Wang, B. Chen, Y. Ye, P. Chongfuangprinya, B. Yang, D. Zhao, and
T. Hong, ‘‘Enhancing distribution system restoration with coordination of
repair crew, electric vehicle, and renewable energy,’’ IEEE Trans. Smart
Grid, vol. 15, no. 4, pp. 3694–3705, Jul. 2024.
[118] C. Yin, X. Wu, and X. Wang, ‘‘Two-stage resilient recovery of unbalanced
distribution system considering intelligent zoning and merging of
microgrids,’’ IEEE Trans. Smart Grid, vol. 15, no. 6, pp. 5555–5567,
Nov. 2024.
[119] Y. Cao, B. Zhou, C. Y. Chung, K. Zhou, L. Zhu, and Z. Shuai, ‘‘Resilience-
oriented coordinated topology reconfiguration of electricity and drainage
networks with distributed mobile emergency resources,’’ IEEE Trans.
Smart Grid, vol. 16, no. 1, pp. 786–800, Jan. 2025.
[120] M. Huang, Y. Li, J. Yang, M. Wang, W. He, and I. Ngamroo, ‘‘A
distributionally robust post-disaster recovery method for distribution
networks considering line repair and spatiotemporal dynamic scheduling
of mobile energy storage,’’ IET Renew. Power Gener., vol. 19, no. 1,
p. 70027, Jan. 2025.
[121] W. Liu, Q. Xu, M. Qin, and Y. Yang, ‘‘A post-disaster fault recovery
model for distribution networks considering road damage and dual repair
teams,’’ Energies, vol. 17, no. 20, p. 5020, Oct. 2024.
[122] D. Jia, Z. Li, Y. Dong, X. Wang, M. Lin, K. He, X. Yang, and J. Liu,
‘‘Restoration strategy for urban power distribution systems considering
coupling with transportation networks under heavy rainstorm disasters,’’
Energies, vol. 18, no. 2, p. 422, Jan. 2025.
[123] B. Li, Y. Chen, W. Wei, S. Huang, and S. Mei, ‘‘Resilient restoration of
distribution systems in coordination with electric bus scheduling,’’ IEEE
Trans. Smart Grid, vol. 12, no. 4, pp. 3314–3325, Jul. 2021.
[124] J. M. Home-Ortiz, O. D. Melgar-Dominguez, M. S. Javadi,
J. R. S. Mantovani, and J. P. S. Catalão, ‘‘Improvement of the distribution
systems resilience via operational resources and demand response,’’
IEEE Trans. Ind. Appl., vol. 58, no. 5, pp. 5966–5976, Sep. 2022.
[125] P. Prabawa and D.-H. Choi, ‘‘Multi-agent framework for service restora-
tion in distribution systems with distributed generators and static/mobile
energy storage systems,’’ IEEE Access, vol. 8, pp. 51736–51752, 2020.
[126] Q. Sui, F. Wei, C. Wu, X. Lin, and Z. Li, ‘‘Self-sustaining of post-disaster
pelagic island energy systems with mobile multi-energy storages,’’ IEEE
Trans. Smart Grid, vol. 14, no. 4, pp. 2645–2655, Jul. 2023.
[127] A. Abessi, S. Jadid, and M. M. A. Salama, ‘‘A new model for a resilient
distribution system after natural disasters using microgrid formation and
considering ICE cars,’’ IEEE Access, vol. 9, pp. 4616–4629, 2021.
[128] Q. Cui and F. Liu, ‘‘Decentralized restoration of distribution systems with
coupling neighboring microgrids,’’ Heliyon, vol. 10, no. 7, Apr. 2024,
Art. no. e28344.
[129] B. Taheri, D. K. Molzahn, and S. Grijalva, ‘‘Improving distribution
system resilience by undergrounding lines and deploying mobile genera-
tors,’’ Electric Power Syst. Res., vol. 214, Jan. 2023, Art. no. 108804.
[130] Y. Xu, M. Zhao, H. Wu, S. Xiang, and Y. Yuan, ‘‘Coordina-
tion of network reconfiguration and mobile energy storage sys-
tem fleets to facilitate active distribution network restoration under
forecast uncertainty,’’ Frontiers Energy Res., vol. 10, Jan. 2023,
Art. no. 1024282.
[131] S. Zhao, K. Li, M. Yin, J. Yu, Z. Yang, and Y. Li, ‘‘Transportable
energy storage assisted post-disaster restoration of distribution net-
works with renewable generations,’’ Energy, vol. 295, May 2024,
Art. no. 131105.
[132] N. Afsari, S. SeyedShenava, and H. Shayeghi, ‘‘A milp model incor-
porated with the risk management tool for self-healing oriented service
restoration,’’ J. Operation Autom. Power Eng., vol. 12, no. 1, pp. 1–13,
2024.
[133] W. Abdulrazzaq Oraibi, B. Mohammadi-Ivatloo, S. H. Hosseini, and
M. Abapour, ‘‘Multi microgrid framework for resilience enhancement
considering mobile energy storage systems and parking lots,’’ Appl. Sci.,
vol. 13, no. 3, p. 1285, Jan. 2023.
[134] D. K. Mishra, M. J. Ghadi, L. Li, J. Zhang, and M. J. Hossain, ‘‘Active
distribution system resilience quantification and enhancement through
multi-microgrid and mobile energy storage,’’ Appl. Energy, vol. 311,
Apr. 2022, Art. no. 118665.
[135] Z. Li, T. Khrebtova, N. Zhao, Z. Zhang, and Y. Fu, ‘‘Bi-
level service restoration strategy for active distribution system
considering different types of energy supply sources,’’ IET
Gener., Transmiss. Distribution, vol. 14, no. 19, pp. 4186–4194,
Oct. 2020.
[136] L. Kong, H. Zhang, D. Xie, and N. Dai, ‘‘Leveraging electric vehicles to
enhance resilience of interconnected power-transportation system under
natural hazards,’’ IEEE Trans. Transport. Electrific., vol. 11, no. 1,
pp. 1126–1140, Feb. 2025.
[137] J. Liu, Z. Jiao, C. Zhang, K. Ning, R. Shi, and H. Gu, ‘‘Joint
scheme for electric locomotive evacuation and distribution sys-
tem restoration with faults of external power supply systems,’’
IEEE Trans. Transport. Electrific., vol. 10, no. 2, pp. 4252–4267,
Jun. 2024.
[138] X. Jiang, J. Chen, M. Chen, and Z. Wei, ‘‘Multi-stage dynamic post-
disaster recovery strategy for distribution networks considering integrated
energy and transportation networks,’’ CSEE J. Power Energy Syst., vol. 7,
no. 2, pp. 408–420, Mar. 2021.
[139] G. N. V. Mohan, C. N. Bhende, and Y. Raghuwanshi, ‘‘Improv-
ing resiliency of cyber-dependent power distribution network using
UAVs,’’ IEEE Trans. Sustain. Energy, vol. 15, no. 4, pp. 2472–2485,
Oct. 2024.
[140] H. Xiong, Y. Xu, Z. Y. Dong, W. Gan, C. Guo, and M. Yan,
‘‘A real-time robust method for post-disaster load restoration
of coordinated power-transportation system with vehicle-to-grid
response,’’ IEEE Trans. Smart Grid, vol. 16, no. 4, pp. 3195–3209,
Jul. 2025.
[141] Y. Lin, H. Xiong, Y. Zhou, T. Wang, Y. Lin, and C. Guo, ‘‘Distributionally
robust service restoration for integrated electricity-heating systems
considering secondary strikes of subsequent random events,’’ Appl.
Energy, vol. 380, Feb. 2025, Art. no. 125038.
[142] X. Li, Y. Shi, R. Zhang, X. Zhang, R. Tang, X. Yang, J. Lai, and
Y. Zhang, ‘‘Research on the integration of mobile energy storage system
for enhancing black start capability and resilience in distribution networks
under extreme events,’’ Sustain. Energy, Grids Netw., vol. 43, Sep. 2025,
Art. no. 101724.
[143] H. Momen and S. Jadid, ‘‘Resilience enhancement of power distribution
system using fixed and mobile emergency generators based on deep
reinforcement learning,’’ Eng. Appl. Artif. Intell., vol. 137, Nov. 2024,
Art. no. 109118.
VOLUME 14, 2026 30721
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
[144] R. Zhu, H. Liu, W. Yu, W. Gu, and J. Zhao, ‘‘Distributionally robust
microgrid formation for service restoration in distribution systems against
extended extreme events,’’ Int. J. Electr. Power Energy Syst., vol. 169,
Aug. 2025, Art. no. 110720.
[145] V. Kumari and S. Ganguly, ‘‘A multi-objective mixed integer linear
programming approach for simultaneous optimization of cost and
resilience of power distribution networks,’’ Sustain. Energy, Grids Netw.,
vol. 39, Sep. 2024, Art. no. 101462.
[146] R. Vargas, L. H. Macedo, J. M. Home-Ortiz, and R. Romero, ‘‘Optimal
restoration of distribution systems considering temporary closed-loop
operation,’’ IEEE Syst. J., vol. 15, no. 4, pp. 5483–5494, Dec. 2021.
[147] J. Jian, J. Zhao, H. Ji, L. Bai, J. Xu, P. Li, J. Wu, and C. Wang,
‘‘Supply restoration of data centers in flexible distribution networks with
spatial–temporal regulation,’’ IEEE Trans. Smart Grid, vol. 15, no. 1,
pp. 340–354, Jan. 2024.
[148] R. Vargas, L. H. Macedo, J. M. Home-Ortiz, J. R. S. Mantovani, and
R. Romero, ‘‘Optimal restoration of active distribution systems with
voltage control and closed-loop operation,’’ IEEE Trans. Smart Grid,
vol. 12, no. 3, pp. 2295–2306, May 2021.
[149] G. Mohy-Ud-Din, K. M. Muttaqi, and D. Sutanto, ‘‘A hierarchical service
restoration framework for unbalanced active distribution networks based
on DSO and VPP coordination,’’ IEEE Trans. Ind. Appl., vol. 58, no. 2,
pp. 1756–1770, Mar. 2022.
[150] J.-Y. Park, J. Ban, Y.-J. Kim, and J. P. S. Catalão, ‘‘Supplementary
feedforward voltage control in a reconfigurable distribution network
using robust optimization,’’ IEEE Trans. Power Syst., vol. 37, no. 6,
pp. 4385–4399, Nov. 2022.
[151] H. Sekhavatmanesh and R. Cherkaoui, ‘‘A multi-step reconfiguration
model for active distribution network restoration integrating DG start-up
sequences,’’ IEEE Trans. Sustain. Energy, vol. 11, no. 4, pp. 2879–2888,
Oct. 2020.
[152] W. Liu, M. Fu, M. Yang, Y. Yang, L. Wang, R. Wang, and T. Zhao,
‘‘A bi-level interval robust optimization model for service restoration in
flexible distribution networks,’’ IEEE Trans. Power Syst., vol. 36, no. 3,
pp. 1843–1855, May 2021.
[153] H. Yin, Z. Wang, Y. Liu, Y. Qudaih, D. Tang, J. Liu, and
T. Liu, ‘‘Operational reliability assessment of distribution network with
energy storage systems,’’ IEEE Syst. J., vol. 17, no. 1, pp. 629–639,
Mar. 2023.
[154] V. B. Pamshetti, S. Singh, and S. P. Singh, ‘‘Combined impact of
network reconfiguration and volt-VAR control devices on energy savings
in the presence of distributed generation,’’ IEEE Syst. J., vol. 14, no. 1,
pp. 995–1006, Mar. 2020.
[155] S. Nourian and A. Kazemi, ‘‘A two-stage optimization technique for
automated distribution systems self-healing: Leveraging internet data
centers, power-to-hydrogen units, and energy storage systems,’’ J. Energy
Storage, vol. 85, Apr. 2024, Art. no. 111084.
[156] X. Huo, P. Zhang, T. Zhang, S. Sun, Z. Li, and L. Dong, ‘‘Multi-source
coordinated stochastic restoration for SOP in distribution networks with
a two-stage algorithm,’’ Global Energy Interconnection, vol. 6, no. 2,
pp. 141–153, Apr. 2023.
[157] Q. Shi, F. Li, M. Olama, J. Dong, Y. Xue, M. Starke, C. Winstead, and
T. Kuruganti, ‘‘Network reconfiguration and distributed energy resource
scheduling for improved distribution system resilience,’’ Int. J. Electr.
Power Energy Syst., vol. 124, Jan. 2021, Art. no. 106355.
[158] W. Liu, Y. Chen, and F. Ding, ‘‘Distributed generator-based dis-
tribution system service restoration strategy and model-free control
methods,’’ Global Energy Interconnection, vol. 4, no. 2, pp. 126–135,
Apr. 2021.
[159] J. Jian, P. Li, H. Yu, H. Ji, J. Ji, G. Song, J. Yan, J. Wu, and C. Wang,
‘‘Multi-stage supply restoration of active distribution networks with
SOP integration,’’ Sustain. Energy, Grids Netw., vol. 29, Mar. 2022,
Art. no. 100562.
[160] L. Bagherzadeh, H. Shayeghi, S. Pirouzi, M. Shafie-Khah, and
J. P. S. Catalão, ‘‘Coordinated flexible energy and self-healing manage-
ment according to the multi-agent system-based restoration scheme in
active distribution network,’’ IET Renew. Power Gener., vol. 15, no. 8,
pp. 1765–1777, Jun. 2021.
[161] F. C. Sampaio, R. P. S. Leão, R. F. Sampaio, L. S. Melo, and G. C. Barroso,
‘‘A multi-agent-based integrated self-healing and adaptive protection
system for power distribution systems with distributed generation,’’
Electric Power Syst. Res., vol. 188, Nov. 2020, Art. no. 106525.
[162] F. Shen, Q. Wu, Y. Xu, F. Li, F. Teng, and G. Strbac, ‘‘Hierarchical service
restoration scheme for active distribution networks based on ADMM,’’
Int. J. Electr. Power Energy Syst., vol. 118, Jun. 2020, Art. no. 105809.
[163] P. Li, J. Ji, H. Ji, G. Song, C. Wang, and J. Wu, ‘‘Self-healing
oriented supply restoration method based on the coordination of multiple
SOPs in active distribution networks,’’ Energy, vol. 195, Mar. 2020,
Art. no. 116968.
[164] K. Rahmati, R. Ebrahimi, and V. P. Darabad, ‘‘Optimal dynamic
multi-microgrid structuring for improving distribution system resiliency
considering time-varying voltage-dependent load models,’’ Electr. Power
Syst. Res., vol. 221, Aug. 2023, Art. no. 109488.
[165] G. Zhang, X. Yuan, W. Xiong, Q. Feng, and Y. Zhao, ‘‘Research on power
supply recovery control technology of distribution network embedding
with DC links,’’ Int. J. Electr. Power Energy Syst., vol. 152, Oct. 2023,
Art. no. 109265.
[166] C. Lv, R. Liang, W. Jin, Y. Chai, and T. Yang, ‘‘Multi-stage
resilience scheduling of electricity-gas integrated energy system with
multi-level decentralized reserve,’’ Appl. Energy, vol. 317, Jul. 2022,
Art. no. 119165.
[167] F. S. Gazijahani, J. Salehi, and M. Shafie-Khah, ‘‘A parallel fast-
track service restoration strategy relying on sectionalized interdependent
power-gas distribution systems,’’ IEEE Trans. Ind. Informat., vol. 19,
no. 3, pp. 2273–2283, Mar. 2023.
[168] A. Arif, B. Cui, and Z. Wang, ‘‘Switching device-cognizant sequential
distribution system restoration,’’ IEEE Trans. Power Syst., vol. 37, no. 1,
pp. 317–329, Jan. 2022.
[169] M. Tian, Z. Dong, L. Gong, and X. Wang, ‘‘Coordinated repair crew
dispatch problem for cyber–physical distribution system,’’ IEEE Trans.
Smart Grid, vol. 14, no. 3, pp. 2288–2300, May 2023.
[170] J. Li, M. E. Khodayar, and M. R. Feizi, ‘‘Hybrid modeling based
co-optimization of crew dispatch and distribution system restoration
considering multiple uncertainties,’’ IEEE Syst. J., vol. 16, no. 1,
pp. 1278–1288, Mar. 2022.
[171] C. Wang, M. Yan, K. Pang, F. Wen, and F. Teng, ‘‘Cyber-physical
interdependent restoration scheduling for active distribution network via
ad hoc wireless communication,’’ IEEE Trans. Smart Grid, vol. 14, no. 5,
pp. 3413–3426, Sep. 2023.
[172] A. Jalilian, B. Taheri, and D. K. Molzahn, ‘‘Co-optimization of damage
assessment and restoration: A resilience-driven dynamic crew allocation
for power distribution systems,’’ IEEE Trans. Power Syst., vol. 40, no. 1,
pp. 676–688, Jan. 2025.
[173] W. Fu, H. Xie, H. Zhu, H. Wang, L. Jiang, C. Chen, and Z. Bie,
‘‘Coordinated post-disaster restoration for resilient urban distribution
systems: A hybrid quantum-classical approach,’’ Energy, vol. 284,
Dec. 2023, Art. no. 129314.
[174] Y. Chen, Y. Yan, H. Nie, Z. Jiang, and N. Zhou, ‘‘Extensive-form
game-based pre-disaster resilience planning considering post-disaster
restoration decisions,’’ Frontiers Energy Res., vol. 10, Jul. 2022,
Art. no. 889437.
[175] M. Bahrami, M. Vakilian, H. Farzin, and M. Lehtonen, ‘‘Multi-step
island formation and repair dispatch reinforced by mutual assistance after
natural disasters,’’ Int. J. Electr. Power Energy Syst., vol. 126, Mar. 2021,
Art. no. 106572.
[176] F. Zhou, P. Zhou, T. Shi, J. Jing, G. Liang, S. Xu, J. Zhou, and
K. Yang, ‘‘Resilience-oriented repair crew and network reconfiguration
coordinated operational scheduling for post-event restoration,’’ Frontiers
Energy Res., vol. 12, Apr. 2024, Art. no. 1369452.
[177] Y. Zhang and Z. Ding, ‘‘Full-time scale resilience enhancement strategies
for an integrated electricity-gas-transportation coupled system,’’ Appl.
Math. Model., vol. 117, pp. 63–86, May 2023.
[178] Y. Zhang, C. He, X. Liu, L. Nan, T. Liu, and L. Wu, ‘‘Coordinated
restoration of integrated gas-electricity distribution system with dynamic
islanding: A multi-stage stochastic model with nonanticipativity,’’ IEEE
Trans. Power Syst., vol. 40, no. 3, pp. 2165–2178, May 2025.
[179] C. Wang, W. Lin, G. Wang, M. Shahidehpour, Z. Liang, W. Zhang,
and C. Y. Chung, ‘‘Frequency-constrained optimal restoration scheduling
in active distribution networks with dynamic boundaries for networked
microgrids,’’ IEEE Trans. Power Syst., vol. 40, no. 3, pp. 2061–2077,
May 2025.
[180] X. Zhao, Q. Xu, and Y. Yang, ‘‘Service restoration of distribution system
considering novel battery charging and swapping station, repair crews,
and network reconfigurations,’’ J. Modern Power Syst. Clean Energy,
vol. 12, no. 6, pp. 1905–1917, 2024.
30722 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
[181] F. Shen, X. Zheng, M. Lyu, S. Huang, Q. Wu, Y. Shen, P. Wang,
and Y. Zhou, ‘‘Transactive energy-based sequential load restoration of
distribution systems with networked microgrids under uncertainty,’’ IEEE
Trans. Smart Grid, vol. 15, no. 3, pp. 2601–2613, May 2024.
[182] X. Zhu, B. Zeng, Y. Li, and J. Liu, ‘‘Co-optimization of supply and
demand resources for load restoration of distribution system under
extreme weather,’’ IEEE Access, vol. 9, pp. 122907–122923, 2021.
[183] Y. Zhao, J. Lin, Y. Song, and Y. Xu, ‘‘A robust microgrid formation
strategy for resilience enhancement of hydrogen penetrated active
distribution networks,’’ IEEE Trans. Power Syst., vol. 39, no. 2,
pp. 2735–2748, Mar. 2024.
[184] S. Cai, Y. Xie, Q. Wu, M. Zhang, X. Jin, and Z. Xiang, ‘‘Distributionally
robust microgrid formation approach for service restoration under random
contingency,’’ IEEE Trans. Smart Grid, vol. 12, no. 6, pp. 4926–4937,
Nov. 2021.
[185] H. Momen, A. Abessi, S. Jadid, M. Shafie-Khah, and J. P. S. Catalão,
‘‘Load restoration and energy management of a microgrid with distributed
energy resources and electric vehicles participation under a two-stage
stochastic framework,’’ Int. J. Electr. Power Energy Syst., vol. 133,
Dec. 2021, Art. no. 107320.
[186] S. Cai, Y. Xie, Q. Wu, X. Jin, M. Zhang, and Z. Xiang, ‘‘Two-stage
mobile emergency generator dispatch for sequential service restoration
of microgrids in extreme conditions,’’ Int. J. Electr. Power Energy Syst.,
vol. 153, Nov. 2023, Art. no. 109312.
[187] C. Lou, L. Zhang, W. Tang, J. Yang, and L. Min, ‘‘A coordinated
restoration method of three-phase AC unbalanced distribution network
with DC connections and mobile energy storage systems,’’ Int. J. Electr.
Power Energy Syst., vol. 157, Jun. 2024, Art. no. 109895.
[188] S. Wu, Q. Wang, and C. Miao, ‘‘Distribution network resilience
enhancement strategy considering spatial–temporal migration of flexible
resources on supply and demand sides,’’ IET Renew. Power Gener.,
vol. 18, no. 7, pp. 1177–1192, May 2024.
[189] S. Ghasemi and J. Moshtagh, ‘‘Distribution system restoration after
extreme events considering distributed generators and static energy
storage systems with mobile energy storage systems dispatch
in transportation systems,’’ Appl. Energy, vol. 310, Mar. 2022,
Art. no. 118507.
[190] Z. Wang, L. Zhang, W. Tang, Y. Chen, and C. Shen, ‘‘Equilibrium
allocation strategy of multiple ESSs considering the economics and
restoration capability in DNs,’’ Appl. Energy, vol. 306, Jan. 2022,
Art. no. 118019.
[191] R. Hemmati, S. Mahdavi, and H. Mehrjerdi, ‘‘A resilient microgrid
formation framework: Mobile battery-swapping station deployment for
effective load restoration and voltage collapse prevention,’’ Energy,
vol. 318, Mar. 2025, Art. no. 134754.
[192] M. Mazidi and M. Kalantar, ‘‘A multi-objective framework for enhancing
distribution grid resilience: Integrating mobile battery energy storage
systems and microgrid formation,’’ J. Renew. Sustain. Energy, vol. 17,
no. 3, May 2025, Art. no. 034103.
[193] A. K. Erenoglu and O. Erdinç, ‘‘Real-time allocation of multi-mobile
resources in integrated distribution and transportation systems for
resilient electrical grid,’’ IEEE Trans. Power Del., vol. 38, no. 2,
pp. 1108–1119, Apr. 2023.
[194] R. You and X. Lu, ‘‘Voltage unbalance compensation in distribution
feeders using soft open points,’’ J. Modern Power Syst. Clean Energy,
vol. 10, no. 4, pp. 1000–1008, Jul. 2022.
[195] L. Desuó N., M. S. S. Fogliatto, H. O. Caetano, B. R. Pereira
J. J. B. A. London, and C. D. Maciel, ‘‘A multilayer system
and optimization framework for team dispatch towards service
recovery,’’ IEEE Trans. Rel., vol. 73, no. 1, pp. 156–169,
Mar. 2024.
[196] B. Li, Y. Chen, W. Wei, S. Huang, Y. Xiong, S. Mei, and Y. Hou, ‘‘Routing
and scheduling of electric buses for resilient restoration of distribution
system,’’ IEEE Trans. Transport. Electrific., vol. 7, no. 4, pp. 2414–2428,
Dec. 2021.
[197] B. Zhang, L. Zhang, W. Tang, Z. Wang, and C. Wang, ‘‘Coordinated
restoration method for electric buses and network reconfigurations in
distribution systems under extreme events,’’ CSEE J. Power Energy Syst.,
vol. 10, no. 5, pp. 1994–2003, 2021.
[198] D. Qiu, Y. Wang, T. Zhang, M. Sun, and G. Strbac, ‘‘Hierarchical multi-
agent reinforcement learning for repair crews dispatch control towards
multi-energy microgrid resilience,’’ Appl. Energy, vol. 336, Apr. 2023,
Art. no. 120826.
[199] Y. Deng, W. Jiang, F. Hu, K. Sun, and J. Yu, ‘‘Resilience-oriented dynamic
distribution network with considering recovery ability of distributed
resources,’’ IEEE J. Emerg. Sel. Topics Circuits Syst., vol. 12, no. 1,
pp. 149–160, Mar. 2022.
[200] Y. N. Belaid, Y.-P. Fang, Z. Zeng, A. Legendre, P. Coudray, and
A. Barros, ‘‘Resilience optimization of wide-area control in smart
distribution grids,’’ IFAC-PapersOnLine, vol. 55, no. 16, pp. 136–141,
2022.
[201] K. Xiahou, W. Du, X. Xu, Z. Lin, Y. Liu, Z. Liu, and Q. Wu, ‘‘Resilience
assessment for hybrid AC/DC cyber-physical power systems under
cascading failures,’’ IEEE Trans. Rel., vol. 74, no. 3, pp. 3442–3453,
Sep. 2025.
[202] F. G. Erdinç, A. Çiçek, and O. Erdinç, ‘‘Resiliency-sensitive decision
making mechanism for a residential community enhanced with bi-
directional operation of fuel cell electric vehicles,’’ Energies, vol. 15,
no. 22, p. 8729, Nov. 2022.
[203] A. Çiçek, ‘‘Resilience-oriented energy operation of a country house
sustained by fishing with renewable sources and hydrogen-based
technologies,’’ Int. J. Hydrogen Energy, vol. 144, pp. 947–963,
Jul. 2025.
[204] B. Li, Y. Chen, W. Wei, Z. Wang, and S. Mei, ‘‘Online coordination
of LNG tube trailer dispatch and resilience restoration of integrated
power-gas distribution systems,’’ IEEE Trans. Smart Grid, vol. 13, no. 3,
pp. 1938–1951, May 2022.
[205] K. Wang, Y. Xue, M. Shahidehpour, X. Chang, Z. Li, Y. Zhou, and H.
Sun, ‘‘Resilience-oriented two-stage restoration considering coordinated
maintenance and reconfiguration in integrated power distribution and
heating systems,’’ IEEE Trans. Sustain. Energy, vol. 16, no. 1,
pp. 124–137, Jan. 2025.
[206] W. Wang, Y. He, H. Wang, H. Chen, and X. Xiong, ‘‘Improving
interdependent urban power and gas distribution systems resilience
through optimal scheduling of mobile emergency supply and
repair resources,’’ Rel. Eng. Syst. Saf., vol. 250, Oct. 2024,
Art. no. 110303.
[207] S. Nahi, K. Zare, and F. Faghihi, ‘‘Self-healing service for lowest
load shedding in distribution networks using responsive loads and
subcontractor feeder,’’ Sustain. Energy, Grids Netw., vol. 32, Dec. 2022,
Art. no. 100863.
[208] W. Wang, X. Xiong, Y. He, J. Hu, and H. Chen, ‘‘Scheduling of separable
mobile energy storage systems with mobile generators and fuel tankers
to boost distribution system resilience,’’ IEEE Trans. Smart Grid, vol. 13,
no. 1, pp. 443–457, Jan. 2022.
[209] M. Song, R. Deng, X. Yan, W. Sun, C. Gao, M. Yan, M. Ban, and
S. Xia, ‘‘Two-stage decision-dependent demand response driven by TCLs
for distribution system resilience enhancement,’’ Appl. Energy, vol. 361,
May 2024, Art. no. 122894.
[210] W. Tang, Z. Li, Z. Yu, T. Qian, X. Lian, and X. Chen, ‘‘Cost-
optimal operation and recovery method for power distribution sys-
tems considering multiple flexible resources and logistics restric-
tions,’’ Sustain. Energy Technol. Assessments, vol. 49, Feb. 2022,
Art. no. 101761.
[211] X. Yang, C. Xu, J. Wen, Y. Zhang, Q. Wu, W. Zuo, and S. Cheng,
‘‘Cooperative repair scheduling and service restoration for distribution
systems with soft open points,’’ IEEE Trans. Smart Grid, vol. 14, no. 3,
pp. 1827–1842, May 2023.
[212] P. K. Ganivada, T. H. M. El-Fouly, H. H. Zeineldin, and
A. Al-Durra, ‘‘Optimal siting and sizing of mobile-static storage
mix in distribution systems with high renewable energy resources
penetration,’’ Electric Power Syst. Res., vol. 226, Jan. 2024,
Art. no. 109860.
[213] S. Yao, P. Wang, X. Liu, H. Zhang, and T. Zhao, ‘‘Rolling
optimization of mobile energy storage fleets for resilient service
restoration,’’ IEEE Trans. Smart Grid, vol. 11, no. 2, pp. 1030–1043,
Mar. 2020.
[214] F. Liu, C. Chen, C. Lin, G. Li, H. Xie, and Z. Bie, ‘‘Utilizing
aggregated distributed renewable energy sources with control
coordination for resilient distribution system restoration,’’
IEEE Trans. Sustain. Energy, vol. 14, no. 2, pp. 1043–1056,
Apr. 2023.
[215] H. Xie, H. Zhu, and J. Fan, ‘‘Post-disaster distribution system
restoration with unmanned aerial vehicle inspection for uncertain fault
locations,’’ Smart Power Energy Secur., vol. 1, no. 1, pp. 49–64,
Mar. 2025.
VOLUME 14, 2026 30723
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
[216] H. Zhu, H. Xie, L. Tang, W. Fu, and J. Gao, ‘‘Robust post-disaster
repair crew dispatch for distribution systems considering the uncertainty
of switches,’’ Int. J. Electr. Power Energy Syst., vol. 155, Jan. 2024,
Art. no. 109550.
[217] R. Tao, D. Zhao, H. Wang, and X. Xia, ‘‘Multi-stage defender-
attacker-defender model for distribution system resilience enhancement
in ice storms with line hardening, mobile device and repair crew
dispatching,’’ CSEE J. Power Energy Syst., vol. 9, no. 3, pp. 1–15,
2022.
[218] S. Cai, Y. Xie, Q. Wu, Z. Xiang, X. Jin, and M. Zhang, ‘‘Robust
coordination of multiple power sources for sequential service restoration
of distribution systems,’’ Int. J. Electr. Power Energy Syst., vol. 131,
Oct. 2021, Art. no. 107068.
[219] L. Zhang, B. Zhang, W. Tang, Y. Lu, C. Zhao, and Q. Zhang,
‘‘A coordinated restoration method of hybrid AC–DC distribution
network with electric buses considering transportation system influ-
ence,’’ IEEE Trans. Ind. Informat., vol. 18, no. 11, pp. 8236–8246,
Nov. 2022.
[220] Y. Xu, Y. Xing, G. Zhang, J. Li, H. An, O. Bamisile, and Q. Huang,
‘‘Multi-objective resilient recovery strategy for urban wind-solar-MPS-
EV electric system after disastrous events,’’ Appl. Energy, vol. 369,
Sep. 2024, Art. no. 123551.
[221] Y. Wang, Y. Xu, J. Li, C. Li, J. He, J. Liu, and Q. Zhang, ‘‘Dynamic load
restoration considering the interdependencies between power distribution
systems and urban transportation systems,’’ CSEE J. Power Energy Syst.,
vol. 6, no. 4, pp. 772–781, Dec. 2020.
[222] A. K. Erenoğlu and O. Erdinç, ‘‘Post-event restoration strategy
for coupled distribution-transportation system utilizing spatiotempo-
ral flexibility of mobile emergency generator and mobile energy
storage system,’’ Electric Power Syst. Res., vol. 199, Oct. 2021,
Art. no. 107432.
[223] X. Lian, L. Qiu, C. Song, L. Liu, and Z. Xu, ‘‘Enhancing resilience
of power-transportation coupled networks to typhoons: A tri-stage
integration strategy of multi-resources,’’ Sustain. Energy, Grids Netw.,
vol. 43, Sep. 2025, Art. no. 101747.
[224] Z. Wang, X. Zhang, P. Du, F. Li, S. Zhang, and C. Mu, ‘‘Multi-period
resilient model for VSC-based AC–DC HDS considering public-safety
power shutoff to mitigate wildfires,’’ CSEE J. Power Energy Syst., vol. 10,
no. 2, pp. 821–833, 2024.
[225] L. Chen, Y. Jiang, X. Deng, S. Zheng, H. Chen, and M. R. Islam,
‘‘A multi-period restoration approach for resilience increase of active
distribution networks by considering fault rapid recovery and component
repair,’’ Int. J. Electr. Power Energy Syst., vol. 161, Oct. 2024,
Art. no. 110181.
[226] G. Zhang, F. Zhang, X. Zhang, K. Meng, and Z. Y. Dong, ‘‘Sequential
disaster recovery model for distribution systems with co-optimization of
maintenance and restoration crew dispatch,’’ IEEE Trans. Smart Grid,
vol. 11, no. 6, pp. 4700–4713, Nov. 2020.
[227] H. Dai, D. Liu, G. Liu, H. Deng, L. Xin, L. Shang, Z. Liu, Z.
Xu, J. Shi, and C. Chen, ‘‘A method for restoring power supply to
distribution networks considering the coordination of multiple resources
under typhoon-induced waterlogging disasters,’’ Energies, vol. 18, no. 5,
p. 1284, Mar. 2025.
PEDRO EISENKRAEMER (Graduate Student
Member, IEEE) received the bachelor’s degree
in electrical engineering from the Federal Uni-
versity of Santa Maria, Brazil, in 2023. He is
currently pursuing the Ph.D. degree in electrical
engineering with Texas Tech University, Lubbock,
TX, USA. His research interests include power
systems, cybersecurity, SCADA systems, and
critical infrastructure resiliency.
LARISSA SOUTO (Graduate Student Member,
IEEE) received the bachelor’s degree in computer
networks and the M.Sc. degree in electrical
engineering from the Federal University of Santa
Maria, Brazil, in 2019 and 2022, respectively. She
is currently pursuing the Ph.D. degree in electrical
engineering with Texas Tech University, Lubbock,
TX, USA. Her research interests include power
systems, cybersecurity, and intelligent energy
management.
LEANDRO BASTIAS (Graduate Student Member,
IEEE) received the B.S. degree in environmental
civil engineering from the Universidad Católica
del Norte, Chile, in 2019. He is currently pur-
suing the Ph.D. degree in wind science and
engineering with Texas Tech University, Lub-
bock, TX, USA. His research interests include
the resiliency of electrical infrastructure against
extreme weather events, transmission and dis-
tribution co-simulation, and GIS-based energy
planning for grid security.
AGBOOLA B. ALAO (Member, IEEE) received
the B.Sc. degree in electrical/electronic engi-
neering from the University of Ibadan, Ibadan,
Nigeria, in 2005, the M.Sc. degree in control
engineering from the University of Lagos, Nigeria,
in 2010, the master’s degree in electrical engineer-
ing from Texas Tech University, Lubbock, TX,
USA, in 2024, and the Ph.D. degree in electri-
cal engineering, in 2025. His research interests
include renewable energy resources optimization
and management, machine learning applications, power systems control, and
resiliency studies in power systems.
OLATUNJI ADEYANJU (Member, IEEE) received
the M.Eng. degree in power engineering from
the Federal University of Technology, Akure,
Nigeria, in 2016, and the Ph.D. degree in power
and energy systems from the Federal University
of Santa Maria, Santa Maria, Brazil, in 2022.
He is currently a Postdoctoral Research Associate
with the National Wind Institute, Texas Tech
University, Lubbock, TX, USA. His research
interests include smart and microgrids, renewable
energy, decentralized and distributed energy system planning, operation, and
optimization.
30724 VOLUME 14, 2026
P. Eisenkraemer et al.: Systematic Review on Coordinated Restoration Strategies
BHASKAR MITRA (Senior Member, IEEE)
received the bachelor’s degree in electrical engi-
neering from West Bengal University of Tech-
nology, Kolkata, India, in 2013, and the master’s
and Ph.D. degrees in electrical and computer
engineering from the UNC Charlotte, Charlotte,
NC, USA, in 2018 and 2019, respectively. He is
currently a Senior Power Systems Engineer with
the Power Systems Modeling Group, Pacific
Northwest National Laboratory, Richland, WA,
USA. His research interests include the development of fault detection
algorithms using advanced signal processing techniques, load modeling,
development of an optimization framework for resource integration gener-
ation to the power grids, application of signal processing in power systems,
and electric vehicle charging.
MANOHAR CHAMANA (Senior Member, IEEE)
received the B.E. degree in electrical and electron-
ics engineering from Andhra University, Visakha-
patnam, India, in 2009, the M.S. degree in
electrical engineering from Texas Tech University,
Lubbock, TX, USA, in 2011, and the Ph.D. degree
in electrical engineering from the University of
North Carolina, Charlotte, NC, USA, in 2016.
He is currently the Technical Director, an Assistant
Professor, and a Graduate Advisor of renewable
energy with the National Wind Institute. Previously, he was with the Smart
Grid Department, ComEd, Electrical Distribution Utility, and GroupNIRE,
a renewable energy development and testing company. He has authored
several publications in prestigious power and energy journals. His research
interests include modeling and analyzing active distribution networks for
grid services and resiliency benefits, cyber-physical security, building energy
management systems, and the economic impacts of distributed energy
resources.
STEPHEN BAYNE (Senior Member, IEEE)
received the B.S., M.S., and Ph.D. degrees in
electrical engineering from Texas Tech University,
Lubbock, TX, USA, in 1993, 1994, and 1997,
respectively.
He was an Assistant Professor (2009–2014),
a Full Professor (since 2015), the Department
Chair (2021–2022), the Interim Dean (2022–
2023), and the Department Chair (2023–2024)
with Texas Tech University. He is currently the
Vice Chancellor for Innovation and Collaboration, the Executive Director
of the Critical Infrastructure Security Institute, and the John R. Bradford
Endowed Chair in Engineering. His research interests include power
electronics for hybrid electric vehicles, design of compact power electronics
converters, and evaluation of power devices for power electronics and pulse
power applications.
Prof. Bayne’s awards and honors include the Barnie E. Rushing, the Jr.
Faculty Distinguished Research Award, the STEM Disciplines, the TTU
Lockheed Martin Excellence in Engineering Teaching Award, the Army
Greatest Invention Award, and the Army Research Laboratory Achievement
Award for Engineering.
VOLUME 14, 2026 30725