"""The healthcare part of ESCO used by ESCOBio (public ESCO URIs).

MEDICAL_OCCUPATION_IDS: the 106 healthcare occupations of ESCO (ISCO groups 1342, 2211-2269, 3211-3259, 5321-5329).
SKILL_URIS: the 868 sector- or occupation-specific healthcare skills of ESCO.
The label of each URI is written as a comment after it.
"""

# --- 106 medical occupations: ESCO occupations_en.csv, ISCO groups 1342, 2211-2269, 3211-3259, 5321-5329 (label after #) ---
MEDICAL_OCCUPATION_IDS = [
    "http://data.europa.eu/esco/occupation/2dcb5dad-1902-4051-9023-d725485479a7",  # acupuncturist
    "http://data.europa.eu/esco/occupation/36494988-69d2-4420-9db4-eb56605ac983",  # advanced nurse practitioner
    "http://data.europa.eu/esco/occupation/a317e9c2-62d5-4a24-8ad4-5cb7b9db3f3b",  # advanced physiotherapist
    "http://data.europa.eu/esco/occupation/16e65196-3449-4c88-b379-0aa98f43db2b",  # anaesthetic technician
    "http://data.europa.eu/esco/occupation/4a5b3686-eea4-4ba0-b446-33f7b6a95aed",  # anatomical pathology technician
    "http://data.europa.eu/esco/occupation/e6023abf-ced3-4ac9-9437-cc79e4396e3e",  # animal assisted therapist
    "http://data.europa.eu/esco/occupation/754c349d-67d5-48e5-81c1-e84d2fab59d0",  # aromatherapist
    "http://data.europa.eu/esco/occupation/eb48ccbd-75f2-4799-81be-443034858473",  # art therapist
    "http://data.europa.eu/esco/occupation/d1b8c046-3867-423a-84fd-41f7be3a6d29",  # assistant clinical psychologist
    "http://data.europa.eu/esco/occupation/c4d6d07a-ae90-40ce-bc5a-c952805a9bf3",  # audiologist
    "http://data.europa.eu/esco/occupation/521bbfd5-c179-46e3-879b-e74bd6db367c",  # audiology technician
    "http://data.europa.eu/esco/occupation/2e8820ba-5b2d-4572-92a1-942dbd02a6d6",  # biomedical scientist
    "http://data.europa.eu/esco/occupation/b7b17a85-ccd0-4d2f-92f2-7e99839731b0",  # biomedical scientist advanced
    "http://data.europa.eu/esco/occupation/66ca3643-e6f3-4c75-9300-40d813185b3e",  # chiropractic assistant
    "http://data.europa.eu/esco/occupation/49e4e358-8ba3-4a05-8ef9-abb73156f5f7",  # chiropractor
    "http://data.europa.eu/esco/occupation/6219f0ef-6414-4d01-9221-41ac25dcb409",  # clinical coder
    "http://data.europa.eu/esco/occupation/ef909843-97c6-4c48-8038-2e7aefdfcad5",  # clinical informatics manager
    "http://data.europa.eu/esco/occupation/57a73b7c-cf10-4852-b067-c25833fa149e",  # clinical perfusion scientist
    "http://data.europa.eu/esco/occupation/82b5c6dc-6a4d-4415-80d8-5cfedfc54de7",  # clinical trial assistant
    "http://data.europa.eu/esco/occupation/c7ad889f-10fc-4346-b740-bd479ad82b47",  # community health worker
    "http://data.europa.eu/esco/occupation/c2a29b8d-1042-4766-a162-e174c7a77421",  # complementary therapist
    "http://data.europa.eu/esco/occupation/c56bb750-db0b-487b-89f4-82dee6dcab09",  # covid tester
    "http://data.europa.eu/esco/occupation/d117ef65-b253-4f04-bc85-353ef853443a",  # cytotechnologist
    "http://data.europa.eu/esco/occupation/789d9781-8724-4367-936a-3a4cb7c54315",  # dance therapist
    "http://data.europa.eu/esco/occupation/bdc74965-1d1a-4f8e-a490-9cf71f494e02",  # dental chairside assistant
    "http://data.europa.eu/esco/occupation/d18deca3-3063-4970-9ddc-e3c70404a28c",  # dental hygienist
    "http://data.europa.eu/esco/occupation/e52b5707-7097-4dbc-ac61-054e917da241",  # dental practitioner
    "http://data.europa.eu/esco/occupation/76bded28-876a-40b2-9efb-3123c8f14cf6",  # dental technician
    "http://data.europa.eu/esco/occupation/7d092380-1c2e-48fe-81de-0d191b4e96d6",  # diagnostic radiographer
    "http://data.europa.eu/esco/occupation/68bc2af1-96ea-4ec2-8b2f-5cde76472135",  # dietetic technician
    "http://data.europa.eu/esco/occupation/8a53f8d3-d995-4c7b-a70d-d79f76bdcb3f",  # dietitian
    "http://data.europa.eu/esco/occupation/0c041d1e-1841-4acb-b0a1-2c387a61bf65",  # doctors' surgery assistant
    "http://data.europa.eu/esco/occupation/64e909ad-1bd0-493c-a8dc-1afbed0c9c2f",  # emergency ambulance driver
    "http://data.europa.eu/esco/occupation/72913ee1-1696-4d74-b26f-681d17887c58",  # emergency response coordinator
    "http://data.europa.eu/esco/occupation/a092cb70-f3e3-4224-98a3-b97c0114de77",  # environmental health inspector
    "http://data.europa.eu/esco/occupation/1d75ea5a-f902-4b47-8d63-5c6d2a5c0bb5",  # ergonomist
    "http://data.europa.eu/esco/occupation/b560456a-bc4d-41a9-94c8-bf8636147246",  # first aid instructor
    "http://data.europa.eu/esco/occupation/c872187a-079b-413b-8503-7b5dd92abb88",  # food regulatory advisor
    "http://data.europa.eu/esco/occupation/7d8b3c73-20f8-467e-91e4-00378673a2cd",  # food safety inspector
    "http://data.europa.eu/esco/occupation/00ab5610-e715-428f-99f6-b1e5e469dbcd",  # food safety specialist
    "http://data.europa.eu/esco/occupation/71f09c8b-a172-408c-b9e7-32e580e39ff6",  # general practitioner
    "http://data.europa.eu/esco/occupation/b3867d0a-e902-4d88-b0c2-3e0d2cf35c83",  # hazardous materials inspector
    "http://data.europa.eu/esco/occupation/de0856fe-21fa-46d6-88ee-f99d3b4946bc",  # hazardous waste inspector
    "http://data.europa.eu/esco/occupation/2b31f745-f04f-4d2c-9692-4715e1448f80",  # health and safety inspector
    "http://data.europa.eu/esco/occupation/789517fb-95ee-43d1-9530-c2860be1a439",  # health and safety officer
    "http://data.europa.eu/esco/occupation/d38c2107-98f2-47b7-8bb4-f69750d51082",  # healthcare assistant
    "http://data.europa.eu/esco/occupation/43d49e27-302b-439d-bce6-86555527edb5",  # healthcare inspector
    "http://data.europa.eu/esco/occupation/4a29eab1-5f02-4723-a863-e2d5a0614dfa",  # healthcare institution manager
    "http://data.europa.eu/esco/occupation/463558cd-6e02-43a8-a675-d4e65af70431",  # herbal therapist
    "http://data.europa.eu/esco/occupation/1391bdf9-bd61-4fb5-91ca-c29036ab2b60",  # home care aide
    "http://data.europa.eu/esco/occupation/61704d4b-f54b-43e5-a7de-bfd7a76f2f0d",  # homeopath
    "http://data.europa.eu/esco/occupation/5fd099da-218a-460e-bd5b-b42f1b76c67c",  # hospital pharmacist
    "http://data.europa.eu/esco/occupation/a30734bb-2f10-4747-a94c-75f5ec3c63a4",  # hospital porter
    "http://data.europa.eu/esco/occupation/53cdcc84-e5ee-488c-aa09-88084e06d6d7",  # industrial pharmacist
    "http://data.europa.eu/esco/occupation/a41acf2b-fb87-496f-aec3-7c5fdc5e9211",  # industrial waste inspector
    "http://data.europa.eu/esco/occupation/11a6d0f6-e692-4774-aa5f-193b67d31022",  # kinesiologist
    "http://data.europa.eu/esco/occupation/9487f835-b5a9-4742-8ecf-35520911e28c",  # massage therapist
    "http://data.europa.eu/esco/occupation/30194ac4-93b8-4450-8a15-f6f7cbe351cb",  # maternity support worker
    "http://data.europa.eu/esco/occupation/0044c991-c26f-4261-a213-4bd1c0564a4c",  # medical laboratory assistant
    "http://data.europa.eu/esco/occupation/047108c3-f987-40a4-bef0-f2b3407ec16a",  # medical physics expert
    "http://data.europa.eu/esco/occupation/14eb2c85-fce5-40b6-bcd0-46ac99994b0d",  # medical records clerk
    "http://data.europa.eu/esco/occupation/983c2816-a339-4817-97f4-151a9ff3e64d",  # medical records manager
    "http://data.europa.eu/esco/occupation/95cda6a9-a70a-4a93-9442-11d573cb4a02",  # midwife
    "http://data.europa.eu/esco/occupation/3d616092-b4fd-4c14-b0e9-a9119bbbd171",  # music therapist
    "http://data.europa.eu/esco/occupation/5efb4fff-8c5f-4697-9587-034d9f6af094",  # nuclear medicine radiographer
    "http://data.europa.eu/esco/occupation/87d0795a-d41f-47ee-979f-0ab7d73836e7",  # nurse assistant
    "http://data.europa.eu/esco/occupation/8d3e8aaa-791b-4c75-a465-f3f827028f50",  # nurse responsible for general care
    "http://data.europa.eu/esco/occupation/673f3266-ab1a-447d-9b28-fc5838dc07e3",  # occupational health and safety inspector
    "http://data.europa.eu/esco/occupation/33da5532-8c4e-4d1b-b52e-c201ee1bc7ab",  # occupational therapist
    "http://data.europa.eu/esco/occupation/82cbe20d-967c-4161-9ecd-eafc724d171c",  # occupational therapy assistant
    "http://data.europa.eu/esco/occupation/bffbe18a-cb8b-4f90-bd87-7505cd3b16f5",  # optometrist
    "http://data.europa.eu/esco/occupation/771244bf-b204-4e7f-8b25-ee523ae7b791",  # orthoptist
    "http://data.europa.eu/esco/occupation/a7198837-139d-49c7-8fd0-eb8d8c1ee844",  # osteopath
    "http://data.europa.eu/esco/occupation/0b5dfc02-b825-4445-811d-d39ed442657e",  # paramedic in emergency responses
    "http://data.europa.eu/esco/occupation/0f845e64-de8b-431e-9fe3-1bccf8e1c5b9",  # pharmaceutical quality specialist
    "http://data.europa.eu/esco/occupation/7c132147-428b-4ea3-87e1-70f7abb691ce",  # pharmacist
    "http://data.europa.eu/esco/occupation/c1a86d6d-7785-43e1-994b-958eba58fff7",  # pharmacy assistant
    "http://data.europa.eu/esco/occupation/7b74626d-b487-48a1-9e80-47faf9928210",  # pharmacy technician
    "http://data.europa.eu/esco/occupation/5ee264b2-9bc5-40f6-9db3-c87143af6b2d",  # phlebotomist
    "http://data.europa.eu/esco/occupation/006cc1f9-2841-41c3-991a-dc3f2f3bd533",  # physiotherapist
    "http://data.europa.eu/esco/occupation/f88124d7-ee7e-4d21-9036-0658b496c119",  # physiotherapy assistant
    "http://data.europa.eu/esco/occupation/32ac76f6-20a0-469e-8cac-e68634087dd3",  # picture archiving and communication systems administrator
    "http://data.europa.eu/esco/occupation/cf9b6da9-3a59-4780-bec9-500b148b8878",  # podiatrist
    "http://data.europa.eu/esco/occupation/4f08cd74-71c6-43aa-88d4-841e5bb677f7",  # podiatry assistant
    "http://data.europa.eu/esco/occupation/c37d0026-989b-4705-9bcb-30cccd8308fa",  # prepared meals nutritionist
    "http://data.europa.eu/esco/occupation/500b7b14-507c-4c49-816d-c1d0b05b85e4",  # prosthetic-orthotics technician
    "http://data.europa.eu/esco/occupation/929b5c9d-2fbf-44f2-980d-2ac6c0dc212f",  # prosthetist-orthotist
    "http://data.europa.eu/esco/occupation/bf802371-4758-4268-a780-58e3d269831b",  # radiation protection officer
    "http://data.europa.eu/esco/occupation/e139b0a3-3bc5-4c33-bfbf-51ac20ac12fa",  # radiation therapist
    "http://data.europa.eu/esco/occupation/7639a601-6db0-41ed-9fb0-813d9b8beb05",  # radiographer
    "http://data.europa.eu/esco/occupation/f9395e4d-d66f-49ce-a8f5-721991139e79",  # recreational therapist
    "http://data.europa.eu/esco/occupation/7b8b6118-6876-4a71-81a6-4b5fa9bfa221",  # respiratory therapy technician
    "http://data.europa.eu/esco/occupation/b01affdd-c8a9-4121-bc50-a5be17f014eb",  # shiatsu practitioner
    "http://data.europa.eu/esco/occupation/ceda6443-e1dd-4890-b018-42318e3abac2",  # sophrologist
    "http://data.europa.eu/esco/occupation/9b889f07-c39c-464d-b9d9-b2daa650f9ac",  # specialised doctor
    "http://data.europa.eu/esco/occupation/acbb7a20-c947-480d-a07e-868a0ab3eab8",  # specialist biomedical scientist
    "http://data.europa.eu/esco/occupation/be235deb-6181-43ca-8127-7010a689643a",  # specialist chiropractor
    "http://data.europa.eu/esco/occupation/a580e79a-b752-49c1-b033-b5ab2b34bfba",  # specialist dentist
    "http://data.europa.eu/esco/occupation/18e14e61-495b-44cc-a7c6-df4c625934ba",  # specialist nurse
    "http://data.europa.eu/esco/occupation/8db28ebf-8818-4639-aa49-30324901836e",  # specialist pharmacist
    "http://data.europa.eu/esco/occupation/8021f3a2-e3de-43c0-b366-075da74dc5b7",  # speech and language therapist
    "http://data.europa.eu/esco/occupation/7005c266-d1a9-42ac-8c36-b42d5d755463",  # sterile services technician
    "http://data.europa.eu/esco/occupation/abae06d8-525f-4a2d-8bbd-67b559aad8f2",  # temperature screener
    "http://data.europa.eu/esco/occupation/80a2aba7-ef7d-46ef-a8ec-15ff6131c0f1",  # traditional chinese medicine therapist
    "http://data.europa.eu/esco/occupation/1b422c31-f242-46b5-bbdc-aa63885e4b5c",  # transport health and safety inspector
    "http://data.europa.eu/esco/occupation/92be1fac-97c4-4d4d-ada7-f6aa07d6f316",  # waiting list coordinator
]

# --- 868 medical skills: ESCO skills_en.csv, sector/occupation-specific, medical label (used for the optional breakdown and by 08_select_balanced.py) ---
SKILL_URIS = list(dict.fromkeys([
    "http://data.europa.eu/esco/skill/fce2f0ae-7cd5-4b0b-8e41-e2a01ec0b2e9",  # Interpret diagnostic procedures for vascular surgery
    "http://data.europa.eu/esco/skill/9b9244b4-6f62-4834-839b-19e9eba0a407",  # acute care
    "http://data.europa.eu/esco/skill/9fec670e-4427-482f-b2ce-6355cba6b68e",  # adapt hearing tests
    "http://data.europa.eu/esco/skill/0cd351e5-8798-482e-88a0-4d3eb8fec257",  # adjust physiotherapy interventions
    "http://data.europa.eu/esco/skill/468e27bb-d5fa-4062-9d22-97e0d7546717",  # administer anaesthetics to patients
    "http://data.europa.eu/esco/skill/dd297859-0f31-43a4-aa5a-cddd5bf79d71",  # administer immunotherapy
    "http://data.europa.eu/esco/skill/fb89a5bd-8f5e-43fd-9d08-907bd6d6e344",  # administer medication for vision problems
    "http://data.europa.eu/esco/skill/f199955e-870e-4f44-aa65-51694449b6ce",  # administer medication in emergency
    "http://data.europa.eu/esco/skill/1fd57242-267e-46df-bd8c-849fdd593a50",  # administer prescribed medication
    "http://data.europa.eu/esco/skill/aee372b2-0587-48ba-85dd-05cbd1779f81",  # administer radiation treatment
    "http://data.europa.eu/esco/skill/19cfe26e-7360-4455-9721-bb342048df25",  # administer radiotherapy
    "http://data.europa.eu/esco/skill/49ef9f4c-3577-4780-ba2f-d068d1cde7bb",  # administrative tasks in a medical environment
    "http://data.europa.eu/esco/skill/49321bf1-b20e-4aa1-a721-67b0ddfcea73",  # advise customers on audiology products
    "http://data.europa.eu/esco/skill/7ef2fc4f-1d8a-4169-bad3-20f5cd878e35",  # advise food industry
    "http://data.europa.eu/esco/skill/a32ff11a-5f97-4c2e-bbf7-6848814e56e8",  # advise on environmental alterations
    "http://data.europa.eu/esco/skill/8232979d-6aa4-40c9-a12b-5152a52a76b8",  # advise on healthcare users' informed consent
    "http://data.europa.eu/esco/skill/163f98f3-a8a7-4008-be49-87f4c7d27738",  # advise on medical products
    "http://data.europa.eu/esco/skill/5c5dae25-f511-4bdd-bbd4-572ab3e6e962",  # advise on medical records
    "http://data.europa.eu/esco/skill/90ccd1bc-af3f-4c04-b2dd-bef2ba62905d",  # advise on mental health
    "http://data.europa.eu/esco/skill/592bb88c-c063-48a7-9dca-c81f37f724a5",  # advise on poisoning incidents
    "http://data.europa.eu/esco/skill/acd54bcb-4c69-4ee9-a27f-732aec62804d",  # advise on pregnancies at risk
    "http://data.europa.eu/esco/skill/49ba1b34-ae1a-4a6d-8d66-8f1f029d361d",  # advise on pregnancy
    "http://data.europa.eu/esco/skill/1528547a-3524-4355-90c1-3428e2798419",  # advise on prenatal genetic diseases
    "http://data.europa.eu/esco/skill/c823d9a1-5403-4f2d-b9a5-2fada5ee0966",  # advise on rehabilitation exercises
    "http://data.europa.eu/esco/skill/4d2fa936-9983-45c3-986b-fdf82fb65d0d",  # advise patients on infectious diseases when travelling
    "http://data.europa.eu/esco/skill/aa1eb7ac-53a8-4c08-ba6f-3f3196b1cae1",  # advise patients on vision improvement conditions
    "http://data.europa.eu/esco/skill/ee062700-f7ef-4c2f-b6e0-c3438cc40299",  # advocate for healthcare users' needs
    "http://data.europa.eu/esco/skill/394028bf-8dd1-4910-ad46-bc9e8e6e5b6d",  # advocate health
    "http://data.europa.eu/esco/skill/7b0abe5e-ac4d-4416-94b0-747ab497893f",  # allergology
    "http://data.europa.eu/esco/skill/f8f89b7f-901c-462e-bc6d-f7d2ba68f92e",  # anaesthetics
    "http://data.europa.eu/esco/skill/43438fd0-3af5-48f9-8984-495dfc447b0f",  # analgesics
    "http://data.europa.eu/esco/skill/2ebcd941-fdb5-410d-8346-a5b85833331d",  # analyse X-ray imagery
    "http://data.europa.eu/esco/skill/4214d5f6-7f26-4d15-95d6-4e6aa8cd2d0f",  # analyse fish samples for diagnosis
    "http://data.europa.eu/esco/skill/f8156f6b-5e03-455c-a764-098cfcb64475",  # analyse health damaging behaviours
    "http://data.europa.eu/esco/skill/a4559e78-c78d-4292-8b63-c9a4d4549a6e",  # analyse health problems within a given community
    "http://data.europa.eu/esco/skill/3e8e862d-2f1a-40c6-bb6d-d1d7eeb78854",  # analyse large-scale data in healthcare
    "http://data.europa.eu/esco/skill/73e2dbf5-571b-4921-84f4-1d3ee64e4cf6",  # analyse medication's impact on brain
    "http://data.europa.eu/esco/skill/32fff719-0b03-4370-a0f4-25abbce2f221",  # analyse processes influencing health care delivery
    "http://data.europa.eu/esco/skill/60a63e4c-f71d-48ec-8b57-c1e059370478",  # analyse psychological aspects of illness
    "http://data.europa.eu/esco/skill/ae965e49-06f1-442f-87bf-e48fc1e1d8b6",  # analyse quality of nurse care
    "http://data.europa.eu/esco/skill/1d58c862-1100-438a-bea7-34e0c2a36055",  # analytical methods in biomedical sciences
    "http://data.europa.eu/esco/skill/38cd93b5-af8a-4528-a0f0-f8439ccb4b09",  # answer patients' questions
    "http://data.europa.eu/esco/skill/c416bcc9-df5a-42fd-abc9-9949ec072ef3",  # applied kinesiology
    "http://data.europa.eu/esco/skill/53f5e93b-a7f7-4315-9130-857bd62e6ee4",  # applied music therapy
    "http://data.europa.eu/esco/skill/3d7dc568-4b88-4eab-97d8-2fde5cea3df0",  # applied therapeutics related to medicines
    "http://data.europa.eu/esco/skill/b811231c-9398-4996-bd14-48b15a3caaeb",  # apply aromatherapy
    "http://data.europa.eu/esco/skill/8e7e17cf-db69-4191-a856-3a17fe23c5d0",  # apply art therapy interventions
    "http://data.europa.eu/esco/skill/2ffc7a73-7e1d-434a-b498-2b0c056ced1d",  # apply case management
    "http://data.europa.eu/esco/skill/774ef528-897a-4076-a1fc-249ca021eb50",  # apply caseload management
    "http://data.europa.eu/esco/skill/2e5f8663-f123-4eef-ab36-75038428c609",  # apply clinical chiropractic competencies in sport
    "http://data.europa.eu/esco/skill/19c1237d-8760-4820-b245-9648ba7abf62",  # apply clinical psychological treatment
    "http://data.europa.eu/esco/skill/e18a6a3c-4f26-4141-8c72-4b4f01d77914",  # apply context specific clinical competences
    "http://data.europa.eu/esco/skill/ecee574b-4332-4cb4-b81c-d7ac71a0e2e2",  # apply good clinical practices
    "http://data.europa.eu/esco/skill/335c86f4-683e-410d-a708-ab1bb8985b10",  # apply health psychological measures
    "http://data.europa.eu/esco/skill/1907a2d7-c974-4ff2-ab08-d0324515a200",  # apply hypno-psychotherapy
    "http://data.europa.eu/esco/skill/5afd3d7b-7599-4e2a-8ce8-c4057b3a8ad2",  # apply massage oil
    "http://data.europa.eu/esco/skill/8a13f5ba-6630-4f41-a2e3-8cb7202bc932",  # apply medical imaging techniques
    "http://data.europa.eu/esco/skill/a6145363-e52f-4f82-bac7-800fb268e54c",  # apply music therapy assessment methods
    "http://data.europa.eu/esco/skill/ba58df00-0b43-42a3-89e4-0dca7aa069fb",  # apply music therapy methods
    "http://data.europa.eu/esco/skill/52120caa-3b67-4f5f-b46a-5de42777e2de",  # apply music therapy termination methods
    "http://data.europa.eu/esco/skill/5538b28d-7f3e-4645-a26d-c5de81edbace",  # apply music therapy treatment methods
    "http://data.europa.eu/esco/skill/a28e8141-89ee-4b24-a3bb-1aebcc56c72d",  # apply nursing care in long-term care
    "http://data.europa.eu/esco/skill/7a63f944-6948-4ae4-9c1f-d08e492535c9",  # apply person-centred care
    "http://data.europa.eu/esco/skill/1fd51289-0490-409f-8074-08af9382b7d0",  # apply prescribed herbicides
    "http://data.europa.eu/esco/skill/fca51799-19db-434b-b18a-3d5ea2d2ffb2",  # apply psychoanalysis
    "http://data.europa.eu/esco/skill/b61124b7-3a6d-4f76-96cb-8e2214b79484",  # apply radiological health sciences
    "http://data.europa.eu/esco/skill/ddb8588c-7b89-4f38-ab5b-0d3e60b8c34d",  # apply systemic therapy
    "http://data.europa.eu/esco/skill/8460496d-aa54-495f-af9a-a4b571a5f994",  # apply techniques of occupational therapy
    "http://data.europa.eu/esco/skill/5f847c9e-38cf-4506-aa1e-58ab1a8c9c8c",  # apply thermotherapy
    "http://data.europa.eu/esco/skill/fa845322-85c4-42cb-b230-c1d43d308f02",  # apply wound dressings
    "http://data.europa.eu/esco/skill/2e040fb0-66b9-4529-bec6-466472b60773",  # archive healthcare users' records
    "http://data.europa.eu/esco/skill/c5b56e63-9cd6-470d-97aa-6e3148752312",  # arrange in-home services for patients
    "http://data.europa.eu/esco/skill/1b5b4ecb-0c8a-48cd-a512-ef0007de2a27",  # arrange surgery operating site
    "http://data.europa.eu/esco/skill/c07a22bb-565e-4eb6-bb1e-a333b4297946",  # assess art therapy sessions
    "http://data.europa.eu/esco/skill/d5a7a793-78d2-4a11-baa1-1c9376f5e508",  # assess equid footcare requirements
    "http://data.europa.eu/esco/skill/f6ed6d0b-cb2d-4a73-9707-97fdf4288d3c",  # assess health services within the community
    "http://data.europa.eu/esco/skill/e9e08a59-f697-434c-a955-39623650be9d",  # assess healthcare users' risk for harm
    "http://data.europa.eu/esco/skill/f19e3045-d061-4e33-bfe9-1cd1b8625452",  # assess lameness in horses
    "http://data.europa.eu/esco/skill/99d1ec37-e867-4b42-ac08-bee620936601",  # assess music therapy sessions
    "http://data.europa.eu/esco/skill/bfe54838-37e3-44b5-a387-97ef728410df",  # assess patients after surgery
    "http://data.europa.eu/esco/skill/2aeba392-5961-451f-a02f-09b63c7fbb3d",  # assess referred healthcare users
    "http://data.europa.eu/esco/skill/8d927aab-9202-4c02-9f39-5d478458f25c",  # assess social service users' situation
    "http://data.europa.eu/esco/skill/ae8f9a47-aff5-4ffc-9521-a1204f252b02",  # assess the patient's therapeutic needs
    "http://data.europa.eu/esco/skill/9d6d6a3b-352a-4b7a-ad37-c14595486587",  # assist ambulance paramedics
    "http://data.europa.eu/esco/skill/c0c0a69c-8040-4cc6-9c66-75fe398d9cf3",  # assist audiologists with screening
    "http://data.europa.eu/esco/skill/ed8e99d5-68c0-4f1b-8356-8fa963f6d75f",  # assist blood sample collection
    "http://data.europa.eu/esco/skill/6f2ac3e9-859e-442e-91fd-2db1a2bc8467",  # assist healthcare users achieve autonomy
    "http://data.europa.eu/esco/skill/9153d8b4-f8ac-4a2c-99d2-383f5c129af1",  # assist in epilepsy surgery
    "http://data.europa.eu/esco/skill/25b762be-23eb-4165-aa05-64663de3e654",  # assist in performing physical exercises
    "http://data.europa.eu/esco/skill/d2f78372-c23b-41ef-bce3-2874f587579c",  # assist in the administration of medication to elderly
    "http://data.europa.eu/esco/skill/d562c400-953a-4620-a191-ffefb5c322b8",  # assist on pregnancy abnormality
    "http://data.europa.eu/esco/skill/2435cec5-38ed-4ec2-8cbe-57381ffcf353",  # assist patients with rehabilitation
    "http://data.europa.eu/esco/skill/248951cc-3b10-447f-a4b2-0037e6e7a9ab",  # assist patients with special needs
    "http://data.europa.eu/esco/skill/54c8619a-3ae2-4e3c-8c05-a8f4586aa557",  # assist physiotherapists
    "http://data.europa.eu/esco/skill/f7fd1900-b7f3-4f7c-88ac-a1c199bb41d7",  # assist the dentist during the dental treatment procedure
    "http://data.europa.eu/esco/skill/5915e97d-ecca-4713-941e-ad7c8c00720b",  # assist with self-medication
    "http://data.europa.eu/esco/skill/3b246ee4-6382-41fd-9b16-89e558abee24",  # assist with vaccination procedures
    "http://data.europa.eu/esco/skill/1a4490c8-e98b-49f0-bdc8-78484a978dc0",  # audiology
    "http://data.europa.eu/esco/skill/112a2d79-fff0-4b9b-92e9-7fe40cd6104b",  # audiometry
    "http://data.europa.eu/esco/skill/becbbfa0-d5e1-4b73-beba-d65e48920360",  # auriculotherapy
    "http://data.europa.eu/esco/skill/4a477e55-fdb6-4fe5-8dec-fcebfa3579d6",  # automated analysers in the medical laboratory
    "http://data.europa.eu/esco/skill/187f82c7-b165-4e6b-b327-704e38e85cdd",  # automotive diagnostic equipment
    "http://data.europa.eu/esco/skill/db42e620-c163-4c9e-9a54-df1b29578e82",  # ayurveda medicine
    "http://data.europa.eu/esco/skill/10643a25-303a-46fb-bc8e-2acb9d4e7a7d",  # balneotherapy
    "http://data.europa.eu/esco/skill/c23d5c30-f9ce-4ffb-9c27-de3c9119e244",  # behavioural therapy
    "http://data.europa.eu/esco/skill/1d1b0108-3d56-45e2-bf0a-dca06a8ee5e3",  # bioethics
    "http://data.europa.eu/esco/skill/f0ee650c-b2e3-436b-a364-31c95d4626e4",  # biomarkers
    "http://data.europa.eu/esco/skill/20b70928-55dd-4a08-9e67-eeb401d1a56f",  # biomechanics of sport performance
    "http://data.europa.eu/esco/skill/4309691a-e389-42f6-a539-6965a440fec9",  # biomedical scientists' role in health care system
    "http://data.europa.eu/esco/skill/10f08e82-ee2f-4790-a43d-5fd3f9b8a392",  # biomedicine
    "http://data.europa.eu/esco/skill/1492f016-379c-4dbe-a3f6-6b486c103b8f",  # bobath therapy
    "http://data.europa.eu/esco/skill/2a58e994-74b9-4211-85ac-cfb409a9b667",  # botany
    "http://data.europa.eu/esco/skill/8dd866b9-ec50-4037-ba4e-bb56defc1bd2",  # brief hospital staff
    "http://data.europa.eu/esco/skill/d37c3b99-7e6c-44b6-81ea-f5d6e0b71a8d",  # cardiology
    "http://data.europa.eu/esco/skill/03006fd3-254f-44bc-aa8f-dfe1c727463e",  # cardiovascular system
    "http://data.europa.eu/esco/skill/84dfe7a9-2765-44c6-a5dd-d03c4e1a65c0",  # carry out biopsy
    "http://data.europa.eu/esco/skill/348cd611-cdb6-4709-b1d6-8cd7faff8fae",  # carry out equine dental procedures
    "http://data.europa.eu/esco/skill/266a3d52-5b86-45d7-b980-52be1a647fc7",  # carry out feeding operations
    "http://data.europa.eu/esco/skill/fa477985-066a-4d7f-972f-c21d0d1095a6",  # carry out invasive cardiovascular procedures
    "http://data.europa.eu/esco/skill/b82fffce-9874-4c6f-b1b9-e8b61d7ecfdb",  # carry out local anesthesia in dental procedures
    "http://data.europa.eu/esco/skill/ef1e6c93-2a90-4abf-951b-a8ae283d368d",  # carry out nurse-led discharge
    "http://data.europa.eu/esco/skill/eb8f12d9-8a94-4dd9-9d41-6262fd9d7fd8",  # carry out orthoptic treatments
    "http://data.europa.eu/esco/skill/a60a7887-8f7f-4512-a81a-97ee4dce2c47",  # carry out preparations for fish disease specialist
    "http://data.europa.eu/esco/skill/8aa4eb46-b5d7-454a-875d-9c12719007ce",  # carry out preventative internal medicine interventions
    "http://data.europa.eu/esco/skill/d40fc63c-558e-4107-8b19-fde1dae16eb5",  # carry out psychiatric assessment of child
    "http://data.europa.eu/esco/skill/7666e121-32a4-40c9-90a7-6dc024985475",  # carry out treatment prescribed by doctors
    "http://data.europa.eu/esco/skill/1c6736c2-77de-419c-9b84-8932e15abc21",  # carry out wound care
    "http://data.europa.eu/esco/skill/b6612dac-d394-41d8-9688-95a0e3039f05",  # challenge patient behaviour by means of art
    "http://data.europa.eu/esco/skill/f024dd81-76a9-4d84-950e-7c6d1383a403",  # check for medication expiry terms
    "http://data.europa.eu/esco/skill/030de41b-bb8b-4e4b-859c-9afd4c17605b",  # check information on prescriptions
    "http://data.europa.eu/esco/skill/a1da6111-1b0b-438b-b4bb-365af3202c30",  # child psychiatry
    "http://data.europa.eu/esco/skill/1b04fdae-b2b7-469d-bbe4-420a32b82071",  # chiropractic terminology
    "http://data.europa.eu/esco/skill/572c3e87-61ed-4271-9c95-148837deae5e",  # citizen involvement in healthcare
    "http://data.europa.eu/esco/skill/ff9a3bec-d0df-4a6f-ac60-a14a3486b764",  # clean patients' ear canals
    "http://data.europa.eu/esco/skill/3fe84b03-b2a5-450e-9210-10c124af738c",  # client-centred counselling
    "http://data.europa.eu/esco/skill/50d38d64-9ad7-42b9-be8f-d329c1422558",  # clinical biology
    "http://data.europa.eu/esco/skill/cf0b92de-4bd0-46ee-b383-7765b4cbcac9",  # clinical coding
    "http://data.europa.eu/esco/skill/a5a21732-eb04-4f94-a72f-c138b3f7c33f",  # clinical decision-making at advanced practice
    "http://data.europa.eu/esco/skill/c35fc70f-20b6-4798-8907-510c736c41ab",  # clinical disciplines in dentistry
    "http://data.europa.eu/esco/skill/ab8c5c8f-acf0-4f35-b0fc-8e18ce5fb90b",  # clinical examinations in dietetics
    "http://data.europa.eu/esco/skill/d5e7da40-2571-43da-a5ae-0f82c151255f",  # clinical immunopathology
    "http://data.europa.eu/esco/skill/ebf38025-7180-45f4-83da-79292a366c1a",  # clinical neurophysiology
    "http://data.europa.eu/esco/skill/81b63a80-099d-47e3-8582-14703a6c5816",  # clinical perfusion
    "http://data.europa.eu/esco/skill/8a9e00a5-b795-4cde-b744-ec2f2ce4ed88",  # clinical psychological treatment
    "http://data.europa.eu/esco/skill/08591546-e9bc-47fc-97b3-8663b3713a5f",  # clinical reports
    "http://data.europa.eu/esco/skill/ad05c2bf-3905-4e4c-bd56-6fcfdebc994c",  # clinical science
    "http://data.europa.eu/esco/skill/80d3bfd0-5781-4c8e-a8d8-54146e22af21",  # clinical social work
    "http://data.europa.eu/esco/skill/d5c8ec12-202d-4b39-a71e-b6dcc24a358b",  # coach individuals in specialised nursing care
    "http://data.europa.eu/esco/skill/561d0714-aebc-4275-8061-6924a4fb4e7e",  # cognitive behavioural therapy
    "http://data.europa.eu/esco/skill/1f6579b0-11e6-4eb2-82d0-5f2d27cc11d6",  # collect biological samples from patients
    "http://data.europa.eu/esco/skill/cbaeb978-87a0-450f-b6fd-6231dffcf3da",  # collect fish samples for diagnosis
    "http://data.europa.eu/esco/skill/cea46a1b-d29a-4373-8c39-e465a90756ac",  # collect healthcare user data under supervision
    "http://data.europa.eu/esco/skill/7d08e3cd-3a68-4568-8273-5b53ac0cbc71",  # collect healthcare user's general data
    "http://data.europa.eu/esco/skill/b22828a8-18e7-4639-8fbd-f2b33594382d",  # collect statistics on medical records
    "http://data.europa.eu/esco/skill/268f3f0d-252e-4f61-9d96-1a87f4389ca9",  # communicate in specialised nursing care
    "http://data.europa.eu/esco/skill/3f9eafe9-965d-4397-b095-176809c84eeb",  # community medicine
    "http://data.europa.eu/esco/skill/3e20dad4-2b69-41d8-906f-bea6a317c884",  # community-based rehabilitation
    "http://data.europa.eu/esco/skill/104f5817-978e-419a-a32b-5b5ccfc0f3bb",  # complementary and alternative medicine
    "http://data.europa.eu/esco/skill/a6273028-d8b8-4b83-97c7-7eb1f1055661",  # complete patient journey records
    "http://data.europa.eu/esco/skill/98eb1f3b-3480-416b-bd4b-811946f7e347",  # comply with quality standards related to healthcare practice
    "http://data.europa.eu/esco/skill/b8559266-052b-4291-b46b-2e4fb40221dd",  # conceptualise healthcare user’s needs
    "http://data.europa.eu/esco/skill/1493ddb4-9a46-4e00-b9c8-d8e1c64e8f34",  # conditions for professional practice of clinical psychology
    "http://data.europa.eu/esco/skill/a9ccf7f8-6aeb-4eae-a0c8-4d30bc523aac",  # conditions for professional practice of health psychology
    "http://data.europa.eu/esco/skill/557c86b8-a0bc-4545-bb30-d141b1d60bc1",  # conduct clinical software research
    "http://data.europa.eu/esco/skill/16c2b3fb-3a41-4b0e-bb35-06e659917b02",  # conduct contact tracing interviews
    "http://data.europa.eu/esco/skill/3716971c-6cb3-460b-b00a-eb027e9bf278",  # conduct cupping therapy
    "http://data.europa.eu/esco/skill/a28bc2a8-429d-43bb-ac9c-68716ea15ec0",  # conduct gross examination of tissues
    "http://data.europa.eu/esco/skill/852e6830-f87c-4f35-b6d3-6aee31dc518c",  # conduct physical examination in emergency
    "http://data.europa.eu/esco/skill/a3aff665-ab4a-4a9a-9eba-0cd60cba6517",  # conduct physiotherapy assessment
    "http://data.europa.eu/esco/skill/78cce04d-1a0d-455e-ae52-b4d5715a3e8e",  # conduct podiatry consultation
    "http://data.europa.eu/esco/skill/6af2f535-433b-4c38-b31b-ab14a8bac266",  # conduct preoperative investigations
    "http://data.europa.eu/esco/skill/66f8d657-ce46-4a8c-a3f5-60ff7fb6ba35",  # conduct psychological assessement
    "http://data.europa.eu/esco/skill/ebaff640-cdf2-4917-a2d2-f4b3fa9109db",  # conduct psychotherapy risk assessments
    "http://data.europa.eu/esco/skill/977d2fd6-70f4-47b4-99d4-f7d516aff78e",  # conduct research in advanced nursing care
    "http://data.europa.eu/esco/skill/c9df1379-028e-4d52-b9d2-469877049172",  # conduct research on reproductive medicine
    "http://data.europa.eu/esco/skill/60555243-213b-44df-ab2e-3a79639c0123",  # conduct specialised orthoptic tests
    "http://data.europa.eu/esco/skill/13724e7d-b946-4773-915e-9621340237bc",  # contribute to continuity of health care
    "http://data.europa.eu/esco/skill/3859901a-e2b4-446a-b2ee-fd32f6d9db6f",  # contribute to high level health strategic decisions
    "http://data.europa.eu/esco/skill/e86698a6-ef2b-417c-a2dc-406380e01f10",  # contribute to practice innovation in health care
    "http://data.europa.eu/esco/skill/029e2bb0-6dd8-4600-bb89-ac7480ae8fb0",  # contribute to quality physiotherapy services
    "http://data.europa.eu/esco/skill/e13d2b8f-fc81-4f60-8958-74b8be492ad0",  # contribute to the advancements in specialised nursing care
    "http://data.europa.eu/esco/skill/02053349-bc3a-4945-bcf7-33d2136c14d5",  # control tree diseases
    "http://data.europa.eu/esco/skill/b34a15fe-dc14-43eb-9eb3-c227238a029c",  # convey medical routine information
    "http://data.europa.eu/esco/skill/1df1eb9e-f5d7-4469-a7df-8ba55bac2407",  # coordinate activities across hospitality rooms division
    "http://data.europa.eu/esco/skill/71480db1-a706-47f9-952f-bdc5036e3df3",  # coordinate care
    "http://data.europa.eu/esco/skill/3f15910f-cb1c-4298-a14e-f670e5697f86",  # coordinate redecoration of hospitality establishment
    "http://data.europa.eu/esco/skill/fbfef8ed-cea4-4674-bc9d-71661dd953ff",  # correct dentofacial deformities
    "http://data.europa.eu/esco/skill/1024388a-5601-4d18-bae9-4531a12b774b",  # counsel healthcare users on medicines
    "http://data.europa.eu/esco/skill/7f2cb89b-cd07-48d3-8e29-0082942284ef",  # counsel on nutrition and its impact on oral health
    "http://data.europa.eu/esco/skill/7b7a4d5c-f0d6-4e76-8eee-4c052efea07d",  # counsel patient on family concerns
    "http://data.europa.eu/esco/skill/e6881443-3b59-4198-a3e0-61a814424bf4",  # counsel patients on fertility treatments
    "http://data.europa.eu/esco/skill/0fc9b742-ad2e-4ae1-bcc1-5207e0496675",  # counsel patients on improving hearing
    "http://data.europa.eu/esco/skill/7e11b04d-c6b5-458b-a8af-0b12551ea8a0",  # counsel patients on improving speech
    "http://data.europa.eu/esco/skill/6fa43c9c-6178-4046-8b2f-ff5ee131fa33",  # create exercise programmes for health risks
    "http://data.europa.eu/esco/skill/8d1e742f-28f4-4248-9a5d-6ef88a047f18",  # create individual treatment programmes
    "http://data.europa.eu/esco/skill/1bfd3bf6-a289-4c30-b0b0-16aae3434c39",  # creation of clinical psychological opinions
    "http://data.europa.eu/esco/skill/8b85dc08-df56-49b4-a1dd-69c48ac557dc",  # cytopathology
    "http://data.europa.eu/esco/skill/b734affd-dc9b-4d8f-9474-b09f933462f0",  # dance therapy
    "http://data.europa.eu/esco/skill/8451e715-da80-49ca-a292-ef78959dc276",  # dangers of marshalling activity
    "http://data.europa.eu/esco/skill/b83669f2-bf53-47ed-af9f-397c5f2dfd4d",  # deal with departures in accommodation
    "http://data.europa.eu/esco/skill/6c77aeef-327e-440f-8510-74ce5a73bd8a",  # deal with patients' anxiety
    "http://data.europa.eu/esco/skill/06cc28fb-c494-427d-89a7-2dbf9a4245b1",  # deal with unforeseen incidents in hospitality
    "http://data.europa.eu/esco/skill/83aedfbe-5a70-4188-a40f-47c3492105f6",  # decontaminate ambulance interior
    "http://data.europa.eu/esco/skill/092f44f6-8631-460c-a862-f79f5c15dc03",  # delegate emergency care
    "http://data.europa.eu/esco/skill/3597b613-de06-45d8-89a4-6b01ceb1c3a8",  # deliver group sessions on nutrition
    "http://data.europa.eu/esco/skill/83723a7f-e905-4d6c-82ba-f40ab873883d",  # demonstrate intercultural competences in hospitality services
    "http://data.europa.eu/esco/skill/4319f251-014f-4b0d-b78a-1fac68057b58",  # demonstrate technical skills during neurological surgery
    "http://data.europa.eu/esco/skill/469a0364-5a68-46db-882a-4e30ee97aae6",  # dental instrument components
    "http://data.europa.eu/esco/skill/55fed833-b876-4f71-a6f3-534419a9b030",  # dermapathology
    "http://data.europa.eu/esco/skill/e517adf8-0644-4110-aff1-6e64ffb89627",  # dermasurgery techniques
    "http://data.europa.eu/esco/skill/69693912-0fc4-4c07-af34-e3cb24c68f63",  # dermato-venereology
    "http://data.europa.eu/esco/skill/11190c86-bf63-4d98-be9a-fbee97c9f93a",  # dermatology
    "http://data.europa.eu/esco/skill/a0439876-4129-4424-a71c-4f4deb73953d",  # design evaluation methods in music therapy
    "http://data.europa.eu/esco/skill/274c5d19-f5d8-44ca-a718-6bb8f18b46c3",  # design medical devices
    "http://data.europa.eu/esco/skill/c31db791-e28e-4331-81a4-ddceb51d43f6",  # design medical supportive devices
    "http://data.europa.eu/esco/skill/a23ec3ce-f4bb-496b-bbb6-cd73bff8b526",  # design music therapy termination plan
    "http://data.europa.eu/esco/skill/352e1524-c6e0-4a05-81ed-c74ccb71574c",  # design musical events involving patients
    "http://data.europa.eu/esco/skill/32bfacd9-51b7-4757-952e-7f2be2671632",  # determine eye disease progression
    "http://data.europa.eu/esco/skill/a5443429-dac6-4849-9dc9-3b740a42f424",  # determine medical images' diagnostic suitability
    "http://data.europa.eu/esco/skill/d84cda8c-92ac-4b3b-8d04-3d086cba0e7f",  # determine patient's exposure factors
    "http://data.europa.eu/esco/skill/e444719b-8aa0-4e29-b6d3-03d3ada72884",  # develop a repertoire for music therapy sessions
    "http://data.europa.eu/esco/skill/d9992ed2-cc6a-4358-83ff-3d0d5efcb696",  # develop communicable disease control policies
    "http://data.europa.eu/esco/skill/3e895de4-56cd-4ea4-af87-ffaea2c1a812",  # develop educational materials on art therapy
    "http://data.europa.eu/esco/skill/cf1f28c4-ad31-4218-a12d-5656ba9b8497",  # develop educational materials on music therapy
    "http://data.europa.eu/esco/skill/36f3b02f-4511-4be9-a257-94f53513aa84",  # develop fish health and welfare management plans
    "http://data.europa.eu/esco/skill/ab1f5998-7ee8-4123-a420-7e96fb8de143",  # develop management plans to reduce risks in aquaculture
    "http://data.europa.eu/esco/skill/9836f5d5-1471-4403-8c09-82d1187e4912",  # develop medical device test procedures
    "http://data.europa.eu/esco/skill/4a2d006d-8349-482b-9e54-175b9b113d27",  # develop mine rehabilitation plan
    "http://data.europa.eu/esco/skill/541f6f61-40ee-43d3-9f24-a1a5b31c2a34",  # develop physiotherapy services
    "http://data.europa.eu/esco/skill/b63bfc0b-5b35-4019-b909-68ade8d9be66",  # develop plans related to the transfer of care
    "http://data.europa.eu/esco/skill/a30bc8c8-1d7a-4629-82fc-24a0c07a30a2",  # develop stock health programmes
    "http://data.europa.eu/esco/skill/0f62b20e-90ea-446b-b5a4-eb5ece4057b0",  # develop strategic plans for physiotherapy services
    "http://data.europa.eu/esco/skill/73a023d0-888c-4d89-87e4-a03e84395da8",  # develop therapeutic relationships
    "http://data.europa.eu/esco/skill/a5515186-a519-4a9f-8876-9aaacf06e0a9",  # develop vaccines
    "http://data.europa.eu/esco/skill/3d294b92-1024-48bc-999e-5c5d687659d9",  # development economics
    "http://data.europa.eu/esco/skill/da165530-15aa-417c-b2e6-9bac1bfe0fe5",  # development trends in radiography
    "http://data.europa.eu/esco/skill/9fe18ec3-08c3-4830-bca2-6f025216ac76",  # developmental possibilities in music therapy interventions
    "http://data.europa.eu/esco/skill/bc916b78-2b53-4850-a4aa-7d748e99cc0a",  # diagnose abnormalities of dental-facial structures
    "http://data.europa.eu/esco/skill/cc150c03-03b6-47c5-ab2e-8551f8020c89",  # diagnose advanced nursing care
    "http://data.europa.eu/esco/skill/3164ecc3-1ccc-43c6-8d7e-9e9e80b46ae4",  # diagnose brain death
    "http://data.europa.eu/esco/skill/68162174-68c3-4601-840b-5e63c2dd7481",  # diagnose defective engines
    "http://data.europa.eu/esco/skill/b6a22297-3067-4981-92a6-cb9bfe45db69",  # diagnose diseases of ear, nose, and throat
    "http://data.europa.eu/esco/skill/150f7517-4ab9-492a-9db5-f3f53fef44d5",  # diagnose diseases of the vascular system
    "http://data.europa.eu/esco/skill/b7d292ca-b873-407e-a1cf-0e7d1a2149cf",  # diagnose disorders of the urogenital system
    "http://data.europa.eu/esco/skill/71531af4-6d65-432b-a435-e69baa358be4",  # diagnose education problems
    "http://data.europa.eu/esco/skill/822e7177-9868-43b7-a31c-9bea1e8a57ec",  # diagnose fuel systems
    "http://data.europa.eu/esco/skill/e06f9eaa-004e-4999-a75c-36ed1fdc0a5b",  # diagnose genetic diseases
    "http://data.europa.eu/esco/skill/ce82b32c-53ad-4543-9315-7350a2ec059c",  # diagnose hearing impairement
    "http://data.europa.eu/esco/skill/26e517d8-207d-4c1f-9d20-be6a93d0f415",  # diagnose heart conditions
    "http://data.europa.eu/esco/skill/7714b4a3-afa9-4517-a721-bd879a750893",  # diagnose mental disorders
    "http://data.europa.eu/esco/skill/7e5f5597-74bd-4b7f-9443-d8880ab48e42",  # diagnose musculoskeletal conditions
    "http://data.europa.eu/esco/skill/46003629-a579-4d0a-b3ea-80ef890699d6",  # diagnose nursing care
    "http://data.europa.eu/esco/skill/a6b79d32-263b-4e13-bb44-047c6b1f8f5e",  # diagnose patients with immunodeficiencies
    "http://data.europa.eu/esco/skill/39da28ca-7dbc-49d7-8633-ba1b3a4b00c7",  # diagnose problems of the visual system
    "http://data.europa.eu/esco/skill/52743af8-ab5d-4ce3-b877-13d349394456",  # diagnose problems with vehicles
    "http://data.europa.eu/esco/skill/7ecd9100-1deb-4df5-91d3-5f25d4ca450e",  # diagnose psychiatric symptoms
    "http://data.europa.eu/esco/skill/1612575c-22f1-4a36-8b5e-88ed662b8b14",  # diagnose respiratory diseases
    "http://data.europa.eu/esco/skill/2633d227-076a-4e71-a96a-f81ccba7a554",  # diagnose rheumatic diseases
    "http://data.europa.eu/esco/skill/c9e1cb88-bd7c-463d-83b2-2bd197a3114c",  # diagnose speech disorders
    "http://data.europa.eu/esco/skill/d49bfcae-1dbf-4b06-8d34-eb70719ea6ec",  # diagnose tropical diseases
    "http://data.europa.eu/esco/skill/2e49f58a-a8d3-400e-b7bd-d8f8bc703a3e",  # diagnosis of mental health issues
    "http://data.europa.eu/esco/skill/6ad61ee9-f2b4-4257-b424-4294125bcc8a",  # diagnostic immunology techniques
    "http://data.europa.eu/esco/skill/46a5e3ea-e276-4d84-a289-bd1187ac8cb1",  # diagnostic methods in medical laboratory
    "http://data.europa.eu/esco/skill/f190355a-cea5-4cd0-b6cd-a5c3d9a14985",  # dietetics
    "http://data.europa.eu/esco/skill/54411e8e-d62f-46d8-b87b-fce23f8e3bc8",  # disability care
    "http://data.europa.eu/esco/skill/1ccb6921-3599-4d58-86ee-b659b5fa1c2a",  # discuss dental treatment options with patient
    "http://data.europa.eu/esco/skill/e2bc4d45-e630-41a4-af4e-3d1eb9e14c64",  # discuss the end point of therapeutic intervention
    "http://data.europa.eu/esco/skill/f1bc8d78-3310-4a91-aec7-a20df9146dd2",  # disorders affecting self-awareness
    "http://data.europa.eu/esco/skill/24d3dc49-4238-490a-9802-96b146e271fe",  # dispatch ambulance
    "http://data.europa.eu/esco/skill/1fe4c04b-30b6-4d6e-8588-458a145145a3",  # display medical problems
    "http://data.europa.eu/esco/skill/b5a8ce01-a4ae-43c1-b4e4-c44be6804691",  # distribute meals to patients
    "http://data.europa.eu/esco/skill/13dd985b-9baf-43bd-b85b-9f44e2f0bade",  # drive ambulance under emergency conditions
    "http://data.europa.eu/esco/skill/cd12a46a-342c-4695-8046-b1b3da0ef6ed",  # drive ambulance under non-emergency conditions
    "http://data.europa.eu/esco/skill/58e3d762-4222-4b9d-824f-deba76beafc1",  # drive helicopter under emergency conditions
    "http://data.europa.eu/esco/skill/68c5d392-22f4-4b2c-847b-d18a34c22fea",  # drug interaction management
    "http://data.europa.eu/esco/skill/3ba6e7c5-2ae3-4d74-a992-0f100fa404fa",  # edit dictated medical texts
    "http://data.europa.eu/esco/skill/9a5a5a61-15ee-4ffd-9fe9-b5e9fab9b261",  # educate healthcare users on nutrition
    "http://data.europa.eu/esco/skill/913fcf58-07f4-401d-8395-4daeb3a4617f",  # educate on oral healthcare and disease prevention
    "http://data.europa.eu/esco/skill/49af4ea6-4556-47a0-8114-c933951340b5",  # educate on preventing injuries
    "http://data.europa.eu/esco/skill/aef7eab0-ae14-4a8d-8f7b-01a97f0581e7",  # electrotherapy
    "http://data.europa.eu/esco/skill/43429ca9-c787-49dc-a082-8baae817fd2d",  # embalm bodies
    "http://data.europa.eu/esco/skill/fbb8f1a7-c8b5-4722-92c4-814836b86934",  # emergency medicine
    "http://data.europa.eu/esco/skill/28cd3cc4-5b92-47e6-9534-a0e1a4981103",  # emergency surgery
    "http://data.europa.eu/esco/skill/a48a4b0b-e092-4267-b8df-ee382446a2f4",  # employ specific paramedic techniques in out-of-hospital care
    "http://data.europa.eu/esco/skill/441707bb-9ad3-406c-9975-a6bec96f537b",  # empower individuals, families and groups
    "http://data.europa.eu/esco/skill/a265b3b4-df14-432b-97c7-3d2db3ba6039",  # empower young people
    "http://data.europa.eu/esco/skill/220ab0df-c231-4dc5-9b83-b49b905141fd",  # enable patients to explore artworks
    "http://data.europa.eu/esco/skill/7785cf38-b45e-4e5a-a88c-d693842bfd35",  # encourage healthcare user's self-monitoring
    "http://data.europa.eu/esco/skill/09d48285-7d78-4f27-878c-e54fd0c75cee",  # encourage healthy behaviours
    "http://data.europa.eu/esco/skill/f7ab6cd7-92ba-4e01-8ec1-4019de5b4551",  # endocrine physiology
    "http://data.europa.eu/esco/skill/dfb1271a-7400-4094-8426-d1bcacc7aadc",  # endocrinology
    "http://data.europa.eu/esco/skill/d81a22a2-4f57-4b4d-a3eb-11767238be21",  # engage in physiotherapy research
    "http://data.europa.eu/esco/skill/fadca1ff-c4a9-46ed-9740-a42bd3991618",  # ensure ambulance roadworthiness
    "http://data.europa.eu/esco/skill/56d9bf20-c375-48c3-a5fa-3f93bee8acde",  # ensure compliance with healthcare regulations
    "http://data.europa.eu/esco/skill/979fdc05-7bfe-41f8-b071-7d3ec4c9540b",  # ensure pharmacovigilance
    "http://data.europa.eu/esco/skill/6735ab07-325e-442f-aac9-5256cae5c305",  # ensure the positioning of the patient for surgery
    "http://data.europa.eu/esco/skill/81af8698-9873-4b3d-b6d2-8eb275bf170b",  # environmental threats
    "http://data.europa.eu/esco/skill/4b38ae9d-28a3-467f-a8bb-88ac4696d8cf",  # equine dental diseases
    "http://data.europa.eu/esco/skill/fefd081d-a237-4606-9e37-161ab6babdcb",  # evaluate clinical outcomes of dental hygiene interventions
    "http://data.europa.eu/esco/skill/8d68f734-078b-4df5-b346-b75a2b1814b6",  # evaluate clinical psychological measures
    "http://data.europa.eu/esco/skill/e98a5096-de98-46d2-88c8-951f4029c038",  # evaluate nursing care
    "http://data.europa.eu/esco/skill/6c6dbc9f-5607-4fba-b831-8c814dc71cd6",  # evaluate nutritional value of feeds
    "http://data.europa.eu/esco/skill/ad320551-6c52-4fa3-bee9-558a44ed1e2a",  # evaluate pharmaceutical manufacturing process
    "http://data.europa.eu/esco/skill/22d363fa-45c0-46fd-a68d-e90182ae9791",  # evaluate psychological health measures
    "http://data.europa.eu/esco/skill/9622b720-ee2b-44fb-8cd0-37afc9c183a4",  # evaluate scientific data concerning medicines
    "http://data.europa.eu/esco/skill/50a279eb-fa11-45a8-87f9-cdeec7dadc0f",  # evaluate the psychological impact of hearing problems
    "http://data.europa.eu/esco/skill/9fd3b0ab-8eb4-4790-9733-9d383df53df3",  # evaluation in specialised nursing care
    "http://data.europa.eu/esco/skill/349ba297-53b3-4bb6-9952-5c5e65f7e047",  # evaluation methodologies in paramedic practice
    "http://data.europa.eu/esco/skill/f6a90f59-5a07-4088-b318-e486a42ca58c",  # evidence-based approach in general practice
    "http://data.europa.eu/esco/skill/b729d6bc-326b-46cd-aa63-ea280024b116",  # evidence-based nursing care
    "http://data.europa.eu/esco/skill/64d1250f-1c2b-4bea-929e-626ba927ea35",  # evidence-based radiography practice
    "http://data.europa.eu/esco/skill/b55f1863-706b-4587-a756-5100c3c7ce5c",  # examine conservation issues
    "http://data.europa.eu/esco/skill/2c06746f-0dbf-4319-a50b-ea46ad103af4",  # examine damaged windshields
    "http://data.europa.eu/esco/skill/9d06f8f0-5edd-491f-b3c9-e531e9645f13",  # examine dental models and impressions
    "http://data.europa.eu/esco/skill/58a70ccf-66c6-4ab5-a9b2-6401462e98d8",  # examine healthcare facility
    "http://data.europa.eu/esco/skill/1eb9469c-a11a-4595-be46-96ab15f1397a",  # examine the new-born infant
    "http://data.europa.eu/esco/skill/2aa8d1eb-4c9f-4ba8-bb53-e35ed36fb14b",  # exercise physiology
    "http://data.europa.eu/esco/skill/1d746c11-107f-4994-8ac5-1143bbc5cd14",  # exercise security in hospitals
    "http://data.europa.eu/esco/skill/1edc9d4c-66b5-4268-9b7c-917d3e4b4dc7",  # expert services in clinical psychology
    "http://data.europa.eu/esco/skill/973e711f-5c7a-43b2-9ac7-3ab95505aa00",  # explain the molecular basis of a disease to patients
    "http://data.europa.eu/esco/skill/675d8bf3-6daa-46fa-9762-7238ab38c65d",  # family therapy
    "http://data.europa.eu/esco/skill/e586b882-987b-447e-a833-eaf266c0670d",  # feed broodstock
    "http://data.europa.eu/esco/skill/811ed6d8-701a-4da9-a28b-e2c8a9490210",  # fertiliser products
    "http://data.europa.eu/esco/skill/cf084c37-3f3b-47cf-a044-b18b9a0bc07a",  # finish medical devices
    "http://data.europa.eu/esco/skill/eaa4cdc0-43e0-4388-9b8a-e2779218d10e",  # first response
    "http://data.europa.eu/esco/skill/cacc8765-aee4-492e-a938-d556c912412b",  # fish anatomy
    "http://data.europa.eu/esco/skill/45bd49b2-2e24-4279-89a8-b5ae84e8acf2",  # fit contact lenses
    "http://data.europa.eu/esco/skill/9b9e03bd-b8cd-45d1-8983-7a68e0e63e1f",  # fit dental appliances
    "http://data.europa.eu/esco/skill/e94712c3-6135-4f2d-a169-8b1b0760a741",  # follow code of ethics for biomedical practices
    "http://data.europa.eu/esco/skill/c68841cb-e661-44fa-a007-439de442ddbd",  # follow dentists' instructions
    "http://data.europa.eu/esco/skill/02e235f4-a30a-412a-a06e-1c471ad28678",  # follow procedures to control substances hazardous to health
    "http://data.europa.eu/esco/skill/2a7fbf4c-0bc4-42fb-9245-f70bfae8fb94",  # follow up nutrition care plan
    "http://data.europa.eu/esco/skill/7c3c9f82-b37e-4f2b-8de6-32cc2a604508",  # follow-up after patients' surgery
    "http://data.europa.eu/esco/skill/887274ce-b838-4639-99b3-30e06ca37e58",  # follow-up on healthcare users' treatment
    "http://data.europa.eu/esco/skill/527b4d56-76f9-470a-9a90-cc5203501083",  # follow-up patients with heart attack
    "http://data.europa.eu/esco/skill/e9a68ed0-d96e-4054-b1c3-9bbdc5ed6b46",  # food labels
    "http://data.europa.eu/esco/skill/2879e8f6-037a-49ed-ba73-6f7d7766223e",  # food waste monitoring systems
    "http://data.europa.eu/esco/skill/2465763d-2bc8-4d76-8705-4755a2a120ce",  # foodborne diseases
    "http://data.europa.eu/esco/skill/18591ccc-3c25-43eb-871a-b0fefeee3b93",  # forensic psychiatry
    "http://data.europa.eu/esco/skill/48a63f52-60e3-433a-bd10-7e38d3e503fa",  # formulate a case conceptualisation model for therapy
    "http://data.europa.eu/esco/skill/fd02e17b-05ea-4449-963d-95273199159d",  # formulate a treatment plan
    "http://data.europa.eu/esco/skill/b806b5bb-a5c4-47dc-945c-579d576bc242",  # formulate dietetic intervention
    "http://data.europa.eu/esco/skill/435b5eca-32b3-42c4-8826-a52c74e39a4d",  # fruit and vegetables maceration
    "http://data.europa.eu/esco/skill/6f6ab5de-3b3a-45bd-8d0a-f64956fce991",  # gastroenterological surgery
    "http://data.europa.eu/esco/skill/cb1e8e43-6fc5-4c34-ad4d-f3850144789b",  # general haematology
    "http://data.europa.eu/esco/skill/d62c361a-d772-4009-a6c3-cfc10e5a51f1",  # general surgery
    "http://data.europa.eu/esco/skill/29c60c96-d71c-4a6e-ad81-fca0a4e48925",  # habitat restoration
    "http://data.europa.eu/esco/skill/7e1b9057-a6c1-442c-8ebd-307c64e64026",  # handle horses during dental procedures
    "http://data.europa.eu/esco/skill/3d738d3c-769d-427d-9876-ba39e072b7ba",  # handle larval weaning process
    "http://data.europa.eu/esco/skill/7fd3b5e4-8f7c-461c-8faa-203cf4b2b0fc",  # handle patient trauma
    "http://data.europa.eu/esco/skill/a72fe645-0a41-4459-879e-fcc485800c17",  # handle payments in dentistry
    "http://data.europa.eu/esco/skill/92d199f8-0313-42df-94be-09e12e0ed5a6",  # handle radiopharmaceuticals
    "http://data.europa.eu/esco/skill/0d85dc6f-ea26-49a9-85b9-532441b000e2",  # handle the logistics of medicinal products
    "http://data.europa.eu/esco/skill/7aff2d0c-790a-47e2-a1c3-206eb0fc74d9",  # health psychology
    "http://data.europa.eu/esco/skill/5d7890d5-d229-4b79-a5da-6819e38a52b6",  # health records management
    "http://data.europa.eu/esco/skill/bdb4f02e-72d5-41ca-a662-0498dc3fb070",  # health technology assessment
    "http://data.europa.eu/esco/skill/6ec33857-420a-411b-a313-e8946de36357",  # healthcare administration
    "http://data.europa.eu/esco/skill/a1eef0f4-133f-464a-a8f1-68fe3e8cc1b4",  # healthcare analytics
    "http://data.europa.eu/esco/skill/99814cb0-5f6c-4663-99a4-af28b11d5d2f",  # healthcare data systems
    "http://data.europa.eu/esco/skill/557820b5-b503-45f4-a7a0-6ace64b162a4",  # help healthcare users develop social perceptiveness
    "http://data.europa.eu/esco/skill/b8e6eb75-7e0f-4836-83a8-93ef5f41cec0",  # hepatology
    "http://data.europa.eu/esco/skill/6d7bafbc-dea9-42aa-96ca-c5b8ab47417f",  # history of patient's psychotherapeutic problems
    "http://data.europa.eu/esco/skill/c5564e30-bb56-451e-87cb-79c1279392be",  # homeopathy remedies
    "http://data.europa.eu/esco/skill/8011182a-6c09-4688-92ee-563c435d381e",  # horse anatomy
    "http://data.europa.eu/esco/skill/01a6e6ae-32d5-440a-bdb3-c9ed8a1f57c0",  # human dynamics as part of hospitality security
    "http://data.europa.eu/esco/skill/1e3c2776-fd81-43cd-a6ff-53ada8fcf540",  # identify cause of nutritional imbalance
    "http://data.europa.eu/esco/skill/cbdb26fc-353c-4229-8577-95cc863c309d",  # identify common aquatic species diseases
    "http://data.europa.eu/esco/skill/68698869-c13c-4563-adc7-118b7644f45d",  # identify customer's needs
    "http://data.europa.eu/esco/skill/0c671e20-7a3b-442a-977a-3a085baaf338",  # identify emerging issues in humanitarian area
    "http://data.europa.eu/esco/skill/cf1e936b-9689-487e-96e2-1bbb254ac12e",  # identify health objectives
    "http://data.europa.eu/esco/skill/b3c5a116-8938-42b5-8e45-5fc74314856f",  # identify innovative concepts in packaging
    "http://data.europa.eu/esco/skill/7d8ca06a-f737-4927-96f2-de4f2cd15895",  # identify mental health issues
    "http://data.europa.eu/esco/skill/5ca788c2-dca7-44d3-bb54-7a706ae3e837",  # identify parts requested by customers
    "http://data.europa.eu/esco/skill/b6ba2228-2275-4590-8bad-4d938dbbb120",  # identify patients' behaviours
    "http://data.europa.eu/esco/skill/9ec07ba9-f876-4dce-92b1-9e0cd68aa969",  # identify patients' medical records
    "http://data.europa.eu/esco/skill/9bd51326-b2eb-451f-8aa7-c16d428c5e48",  # identify pricing opportunities
    "http://data.europa.eu/esco/skill/432439cc-ae2a-4788-8f84-d69297dff68e",  # identify progression of disease
    "http://data.europa.eu/esco/skill/06b61b85-5838-4b6a-9ee2-abc6568e1b38",  # identify the dietetic professional quality of care
    "http://data.europa.eu/esco/skill/ee5e17b9-be48-48c8-a72f-a489988eaf74",  # identify the factors causing changes in food during storage
    "http://data.europa.eu/esco/skill/cb5bac93-9111-4275-af1d-f40b0a73511b",  # identify the health benefits of nutritional changes
    "http://data.europa.eu/esco/skill/b562efb4-e497-4495-a775-27b9da7779ab",  # identify the healthcare user’s personal capacity
    "http://data.europa.eu/esco/skill/1b43a162-4527-4e1a-a189-8c7311d94d66",  # identify vehicles service requirements
    "http://data.europa.eu/esco/skill/9d00803f-5dde-4803-8111-416ed174676f",  # immobilise patients for emergency intervention
    "http://data.europa.eu/esco/skill/c27702fd-7ecc-41fe-8289-47ea069d484a",  # immunotherapy
    "http://data.europa.eu/esco/skill/bf7ea00f-db77-4a95-9b9f-2d12b6d9fcb4",  # implement ICT network diagnostic tools
    "http://data.europa.eu/esco/skill/a6e3e74a-d907-40a7-b7cc-9399afc0176a",  # implement evaluation methods in music therapy
    "http://data.europa.eu/esco/skill/f98e06f5-a09a-4356-b6a8-d55a7d3c5356",  # implement nursing care
    "http://data.europa.eu/esco/skill/da70d0cf-1b0b-43eb-924f-e2a69d0d5390",  # implement quality control procedures for biomedical tests
    "http://data.europa.eu/esco/skill/da7d55a6-e768-4cfa-bb56-46a3eed5388d",  # influence of adjuvant treatment on radiotherapy
    "http://data.europa.eu/esco/skill/45692043-db59-4e26-a965-8f2f6189a52b",  # inform clients of healthy lifestyle benefits
    "http://data.europa.eu/esco/skill/84cbdc3d-b66e-45e0-afc7-d2dda17f2334",  # instruct on allergic reactions to anaesthetics
    "http://data.europa.eu/esco/skill/e2901844-81bd-4759-9a90-d525e486ae49",  # instruct patients on supportive devices
    "http://data.europa.eu/esco/skill/5279200c-d6ed-4099-877c-a8100bb31d86",  # integrate scientific findings into music therapy practice
    "http://data.europa.eu/esco/skill/e862fb43-5acd-4d37-a4a2-63684c164932",  # intensive care medicine
    "http://data.europa.eu/esco/skill/1854ad4a-9789-4596-9a9e-fed7b8a29c50",  # interact with healthcare suppliers
    "http://data.europa.eu/esco/skill/8ed02827-a49f-488a-b5b9-34201dd4fbee",  # interpret diagnostic tests in otorhinolaryngology
    "http://data.europa.eu/esco/skill/88323c78-204d-4b96-81ad-6b52add135c0",  # interpret findings from medical examinations
    "http://data.europa.eu/esco/skill/9fb9f552-917f-4d26-acfb-bbe6d1005b90",  # interpret laboratory data in medical genetics
    "http://data.europa.eu/esco/skill/1be9dd4c-ea8d-485e-8a45-28e8a7ab36d3",  # interpret medical images
    "http://data.europa.eu/esco/skill/8f394713-08f9-4c2d-bb91-f5cbed29ba62",  # interpret prescriptions
    "http://data.europa.eu/esco/skill/9ab25f31-8aa8-4367-bff0-b7c6ca07ac0b",  # interpret urology diagnostic tests
    "http://data.europa.eu/esco/skill/9fa1f26c-f10c-47a3-a4d1-8854579a117d",  # intervene to reduce sub-optimal nutritional status of individuals
    "http://data.europa.eu/esco/skill/d09584de-57ff-450a-8e06-0d0f614f11f8",  # intravenous infusion
    "http://data.europa.eu/esco/skill/7bab3575-28d7-4b29-9429-350cdf214a6f",  # keep records for dental prostheses
    "http://data.europa.eu/esco/skill/f7a76fcc-7159-4eb3-8cbb-865fcc6084ca",  # keep up to date with spa products
    "http://data.europa.eu/esco/skill/26a79a26-7e70-4727-bf1b-eb79febe388a",  # label medical laboratory samples
    "http://data.europa.eu/esco/skill/297acfd7-3efd-4d35-8204-bb3f217fc4ca",  # lactation
    "http://data.europa.eu/esco/skill/f2051d94-4877-4f20-b1c6-31cca9132884",  # lead a team in hospitality service
    "http://data.europa.eu/esco/skill/8b8f9d21-5fae-45df-bc3a-e17e7896e699",  # lead research activities in nursing
    "http://data.europa.eu/esco/skill/06ec0ecb-87fc-47a4-8348-81df2470ff3d",  # lead the dental team
    "http://data.europa.eu/esco/skill/cf6ca1fc-f2be-4deb-bb35-1fffe4099023",  # leadership in nursing
    "http://data.europa.eu/esco/skill/6a04e6da-93e2-40cb-b4ee-d42864cce6fa",  # logopaedics
    "http://data.europa.eu/esco/skill/f5ac9226-0ace-4d34-a1c3-7b3845834a98",  # maintain ICT server
    "http://data.europa.eu/esco/skill/e9c8c216-3190-4581-a0a4-002d5ae7d31e",  # maintain a non-emotional involvement
    "http://data.europa.eu/esco/skill/aec65703-cf0d-42bf-8eda-4eaf3246fa9c",  # maintain ambulance room stock
    "http://data.europa.eu/esco/skill/99579aba-aa0d-40d4-bab4-15f609083527",  # maintain anaesthetic machinery
    "http://data.europa.eu/esco/skill/26b6d86c-4e13-4b3a-90b6-04ea59553465",  # maintain dental instruments
    "http://data.europa.eu/esco/skill/ea6ddade-6674-4e6a-8e93-1ae14fc05981",  # maintain dental station and operatory
    "http://data.europa.eu/esco/skill/51ece34f-c24e-4183-9bf4-9b6f28748aec",  # maintain healthcare user data confidentiality
    "http://data.europa.eu/esco/skill/16d076f8-5ae7-4e93-91df-4cdc13329f99",  # maintain pharmaceutical records
    "http://data.europa.eu/esco/skill/c2ce5a8e-7885-48b7-81fe-3e8a057c47a9",  # maintain pharmacy records
    "http://data.europa.eu/esco/skill/f6ea35a8-4ef0-4e87-8388-491a6b49aaf8",  # maintain physiotherapy equipment
    "http://data.europa.eu/esco/skill/ab1ad155-db0b-4fa0-8bac-856853c47175",  # maintain records of clients' prescriptions
    "http://data.europa.eu/esco/skill/1e48c5d9-b4e2-4069-8ab0-0a2e84e050f5",  # maintain the production of juveniles at the nursery stage
    "http://data.europa.eu/esco/skill/1d7fd6c8-10e3-43cc-b0af-6172eaedf087",  # make clinical decisions
    "http://data.europa.eu/esco/skill/5d805ae9-0d48-423f-b1b1-6d19015e13d1",  # make recommendation on nutrition to public policy makers
    "http://data.europa.eu/esco/skill/d8d261bd-da63-4872-999c-42daef00c9f2",  # make referrals to ophthalmology
    "http://data.europa.eu/esco/skill/277a2eba-ce6d-4ef5-857b-df8a66584839",  # manage a multidisciplinary team involved in patient care
    "http://data.europa.eu/esco/skill/9a350a15-0f93-4c3b-9954-32bd19c8e91e",  # manage acute oncology patients
    "http://data.europa.eu/esco/skill/ea8aa053-2ac6-4f8e-b5d7-8e52b55966c2",  # manage acute pain
    "http://data.europa.eu/esco/skill/445f384e-c0bb-4362-8e44-22f65821f9b6",  # manage adverse reactions to anaesthesia
    "http://data.europa.eu/esco/skill/cae8a697-1047-4da2-ac7d-77065dade235",  # manage adverse reactions to drugs
    "http://data.europa.eu/esco/skill/0b96f260-d768-4c08-aebb-5fc7ccb5aef9",  # manage clinical environments
    "http://data.europa.eu/esco/skill/298a166c-24d6-4635-9731-8376617fb0ff",  # manage communicable disease
    "http://data.europa.eu/esco/skill/ff1c55da-2436-4b6c-a978-a0255e12d39b",  # manage dental emergencies
    "http://data.europa.eu/esco/skill/365a6de0-49a4-44d5-ac01-ebf1c626fb22",  # manage different departments in a hospitality establishment
    "http://data.europa.eu/esco/skill/2f1b740a-8b2c-48c0-a38a-64d347370d1f",  # manage edentulous patients
    "http://data.europa.eu/esco/skill/f7e5e2a0-5039-4bee-b48c-b7a9c7287a43",  # manage gambling hospitality
    "http://data.europa.eu/esco/skill/90a7db00-9262-482d-b50c-12d12b7a7d98",  # manage health promotion activities
    "http://data.europa.eu/esco/skill/05befef9-cb0b-410c-b5fc-f8a3c3598fca",  # manage hospital-acquired infections
    "http://data.europa.eu/esco/skill/f735e153-1f57-4841-afe9-4712cc740054",  # manage multiple patients simultaneously
    "http://data.europa.eu/esco/skill/bd7540e1-ae1f-49bd-9f69-a9af3d0affed",  # manage occupational therapy students
    "http://data.europa.eu/esco/skill/88db9d39-0188-4ef1-a504-35a61f992b4a",  # manage on board hazards
    "http://data.europa.eu/esco/skill/7d77f9d8-4f9e-4b8f-aa93-bcc1c8ac2173",  # manage operations in healthcare institutions
    "http://data.europa.eu/esco/skill/135488ce-f5ba-4238-b7d1-8a1197664ab6",  # manage patients with acute illnesses
    "http://data.europa.eu/esco/skill/0f3ac478-54fa-4305-b077-50e3c0baeb8c",  # manage physiotherapy staff
    "http://data.europa.eu/esco/skill/479944ef-8d2c-4279-b3d1-2b85c761fb30",  # manage radiology information system
    "http://data.europa.eu/esco/skill/5986140f-daac-4a44-9c77-756db279e3ac",  # manage trauma through surgical means
    "http://data.europa.eu/esco/skill/334a91db-48a1-4fee-bbb0-82e97f48c07d",  # manage treatment for HIV affected patients
    "http://data.europa.eu/esco/skill/9023e58e-6d88-41da-b2a0-4ba262f9a572",  # manufacture dental prostheses
    "http://data.europa.eu/esco/skill/1334fb4f-8554-417b-be8e-93bdec4be6f1",  # maxillo-facial, oral, and dental surgery
    "http://data.europa.eu/esco/skill/e929af6c-9e6d-4c61-bf9c-7c3d99e2a8ed",  # maxillofacial surgery
    "http://data.europa.eu/esco/skill/5a181485-2c17-49d4-a68b-3eb0d955f42c",  # measure nutritional health status of patients
    "http://data.europa.eu/esco/skill/d1b289f0-03c5-44bd-bedd-56eb678d33b6",  # measure physical phenomena in healthcare
    "http://data.europa.eu/esco/skill/a10aabfa-beb1-41b1-b8a3-4442b52536e3",  # mechanotherapy
    "http://data.europa.eu/esco/skill/6ccce6e5-d18b-412f-a28e-828ac6dd839b",  # medical contrast agents
    "http://data.europa.eu/esco/skill/f4946c16-1dc0-4c56-9bd3-8b9e68a49277",  # medical device vigilance reporting systems
    "http://data.europa.eu/esco/skill/f9246b8b-d8c4-4c28-ba6c-b50680dd0c79",  # medical dispatch
    "http://data.europa.eu/esco/skill/a80c8f45-aee0-4d57-b297-c5c5f746f8d0",  # medical furniture
    "http://data.europa.eu/esco/skill/3f0cc12d-9838-4f29-bbf2-2939952b15a3",  # medical mycology
    "http://data.europa.eu/esco/skill/a6d728e6-d6ba-424c-ad92-d6831290faf0",  # medical oncology
    "http://data.europa.eu/esco/skill/72246889-9655-4b21-b4ff-48cceae57d03",  # medical parasitology
    "http://data.europa.eu/esco/skill/bea8009d-7d73-4daf-bbe8-39870aa3cceb",  # medical sales industry
    "http://data.europa.eu/esco/skill/4262ddf4-4985-4d23-ba82-f82a226b2bde",  # medication classification
    "http://data.europa.eu/esco/skill/e7468bc3-9f25-4c78-9077-4fd118afa4a4",  # medicines for self-medication
    "http://data.europa.eu/esco/skill/01d80f57-3906-44e9-8592-fd1bd8a35808",  # medico-biological and medical sciences related to dentistry
    "http://data.europa.eu/esco/skill/9cfd8148-f8cb-4512-914a-cfbc0ed3dfbb",  # meet commitments in hospitality
    "http://data.europa.eu/esco/skill/cf4a497e-7e4d-4dc8-9f06-31234b1510fb",  # mentor other health professionals
    "http://data.europa.eu/esco/skill/c0c08d3e-3215-4197-ac64-00a4f7371d80",  # methods of differential diagnosis
    "http://data.europa.eu/esco/skill/5a70f4b8-0e70-4432-b052-6aa33345154f",  # minimise occupational hazards in dentistry practice
    "http://data.europa.eu/esco/skill/071a4197-06b3-4226-b9a1-efd15913280a",  # model medical devices
    "http://data.europa.eu/esco/skill/0b3fa8bb-f7af-464b-9be7-faf9fa75264f",  # monitor aquaculture stock health standards
    "http://data.europa.eu/esco/skill/d3b74d50-7fc9-4051-9335-58d129a4a064",  # monitor basic patients signs
    "http://data.europa.eu/esco/skill/7e7f8ff0-16e8-43cb-a2db-6ffe86b13eb5",  # monitor biomedical equipment stock
    "http://data.europa.eu/esco/skill/5d204ec8-981b-4405-9a82-0b1cb21ca9d3",  # monitor employee's health
    "http://data.europa.eu/esco/skill/2cb23f25-95ff-4349-ac8d-bc4a75c64120",  # monitor fish health status
    "http://data.europa.eu/esco/skill/347b6a67-59ad-4408-bb9c-cfa502867e24",  # monitor forest health
    "http://data.europa.eu/esco/skill/14addffe-fa1a-4679-b3f0-440cdf43c657",  # monitor larval growth
    "http://data.europa.eu/esco/skill/e99ddf41-6085-4b91-9de8-8bf251af9ced",  # monitor patient's health condition
    "http://data.europa.eu/esco/skill/fb57d335-1e7c-4dac-bde6-29bd06c586b7",  # monitor patients during surgery
    "http://data.europa.eu/esco/skill/5efb798e-d299-402a-9a1e-b86347e0b871",  # monitor patients during transfer to hospital
    "http://data.europa.eu/esco/skill/fa01b6c3-82e0-43f1-af78-fd57f832e09a",  # monitor patients' medication
    "http://data.europa.eu/esco/skill/46a8c70b-3894-4ce5-887b-7df4f7456b36",  # monitor patients' progress related to treatment
    "http://data.europa.eu/esco/skill/6aa0f78f-2d68-432b-ab08-e3f504571076",  # monitor pregnancy
    "http://data.europa.eu/esco/skill/453b6898-de72-4ff9-b217-4a3cd377e155",  # monitor service users' health
    "http://data.europa.eu/esco/skill/2472a8c9-06f3-42f0-9c02-93e9ec00c507",  # monitor the effects of medication
    "http://data.europa.eu/esco/skill/eafe89c8-0b80-4c50-86ea-4ceb9f9d57f9",  # monitor the nutrition status of the individual
    "http://data.europa.eu/esco/skill/ad2552dc-fa50-417f-8d05-493089242fd2",  # monitor therapeutic progress
    "http://data.europa.eu/esco/skill/4f21fbb3-5b34-42b3-a6aa-46c24f1a2a83",  # monitor tree health
    "http://data.europa.eu/esco/skill/0d76da6c-b63f-4630-9b23-77d8f90eb8bc",  # monitor waiting list
    "http://data.europa.eu/esco/skill/ef0c52b6-8225-4b65-ba83-5164d0528d1c",  # mouth anatomy
    "http://data.europa.eu/esco/skill/6c252ea9-e7df-4f82-8035-7d7ee742ff0e",  # multi-professional cooperation in health care
    "http://data.europa.eu/esco/skill/c0774269-9660-418c-bf0a-bc0ee10baa83",  # music therapy processes
    "http://data.europa.eu/esco/skill/19629e11-885b-4f57-8eb0-5a3752f07d92",  # music therapy schools
    "http://data.europa.eu/esco/skill/d2ee5710-a332-4fe7-868c-a350d121950c",  # music therapy theories
    "http://data.europa.eu/esco/skill/5b1aecb9-17a6-46ae-8611-c742f11db2f9",  # neonatology
    "http://data.europa.eu/esco/skill/62e8afe1-ddbe-4485-985d-32292ee85112",  # neuro-ophthalmology
    "http://data.europa.eu/esco/skill/3446d034-aa08-4706-ba05-e9cb0d01b5b1",  # neuroanatomy
    "http://data.europa.eu/esco/skill/0bdf0aad-cde4-4885-a2a4-af3e28cc9557",  # neurological surgery
    "http://data.europa.eu/esco/skill/6de1dfc0-4dc3-45c5-8dde-d669d33bbc4a",  # neuropathology
    "http://data.europa.eu/esco/skill/e8b93f3e-fd7f-4eaf-af8b-3f510ec70fe3",  # neuropsychiatry
    "http://data.europa.eu/esco/skill/eadf0f36-cba0-4e68-8458-c91bc60b494d",  # nurse trees
    "http://data.europa.eu/esco/skill/13d96098-2ff0-46b8-b326-b7c0e18cc1f1",  # nutrition
    "http://data.europa.eu/esco/skill/63e6742e-5ee7-4008-a17d-0b2079e7fae0",  # nutrition of healthy persons
    "http://data.europa.eu/esco/skill/c3102a5f-dafd-417c-8210-1eb779a05448",  # nutritional adequacy of food intake
    "http://data.europa.eu/esco/skill/0bd17766-8025-43b2-b22c-768f86d8bbeb",  # observe fish disease symptoms
    "http://data.europa.eu/esco/skill/a33b13de-9108-43f7-a0a2-0542528849ca",  # observe healthcare users
    "http://data.europa.eu/esco/skill/0bf01698-0eaa-4892-ad67-7bcfea0bef92",  # observe patient throughout dental treatment
    "http://data.europa.eu/esco/skill/748d0a23-dce6-4e50-a4cd-834a41f3fffe",  # observe record keeping standards in chiropractics
    "http://data.europa.eu/esco/skill/2e2e0231-b8d7-4819-be7b-8e453bf5f0f7",  # obstetric ultrasonography
    "http://data.europa.eu/esco/skill/6fa0f0de-5630-4a08-a042-a2e07de9208e",  # obstetrics and gynaecology
    "http://data.europa.eu/esco/skill/2a8c1070-b7a6-4e4b-998a-21e885b6fb13",  # obtain healthcare user's medical status information
    "http://data.europa.eu/esco/skill/0f69d0b1-b2a4-4e38-8281-cba49b718303",  # occupational medicine
    "http://data.europa.eu/esco/skill/59c45c3e-c7f7-492a-b03b-b7b28d56f9dd",  # oncologic hormone therapy
    "http://data.europa.eu/esco/skill/d6d3f866-7a35-4712-a5ec-964b20ffb976",  # operate audiological equipment
    "http://data.europa.eu/esco/skill/177569c1-2159-464c-a7d6-cddbe1df6ab9",  # operate breathing equipment
    "http://data.europa.eu/esco/skill/8d17898e-cd9c-444d-b084-8708a5447747",  # operate medical imaging equipment
    "http://data.europa.eu/esco/skill/05d529f7-a76a-4d45-b681-5e03eb505845",  # operate patients with thoracic diseases
    "http://data.europa.eu/esco/skill/3807585e-a35a-4b84-8498-70a63295609a",  # ophthalmology
    "http://data.europa.eu/esco/skill/a4e818ff-7ae7-4774-b8e9-58b8cc656128",  # order customisation of orthopedic products for customers
    "http://data.europa.eu/esco/skill/74fc4291-203e-4082-9f22-8499f584861c",  # order supplies for anaesthesia services
    "http://data.europa.eu/esco/skill/60713654-adc6-4a46-a1b4-2965e641d27c",  # order supplies for audiology services
    "http://data.europa.eu/esco/skill/7f8f7406-f613-4247-90d4-e7d4c83df917",  # organise group music therapy sessions
    "http://data.europa.eu/esco/skill/04880044-9668-45b8-b888-f3d9894bac9f",  # organise homecare for patients
    "http://data.europa.eu/esco/skill/385191f3-436b-4b6e-a2d5-30072aedb690",  # organise operations of residential care services
    "http://data.europa.eu/esco/skill/1a2c6b6e-4878-493b-96a3-876e89259230",  # organise public oral health programmes
    "http://data.europa.eu/esco/skill/c7a989eb-a8dc-4ecb-9944-3bbac9088c3c",  # organise relapse prevention
    "http://data.europa.eu/esco/skill/4cb4178d-077a-42f0-9b09-b09b14c28756",  # orthodontics
    "http://data.europa.eu/esco/skill/b5b00d74-1425-4dd5-b2d3-f45fb8ef1410",  # orthopaedic conditions
    "http://data.europa.eu/esco/skill/30ba7d0f-f410-4ec8-8f0d-89619f774539",  # orthopaedic goods industry
    "http://data.europa.eu/esco/skill/190be8c6-69a6-4aff-8320-473aee68d4c8",  # orthopaedic manual physiotherapy
    "http://data.europa.eu/esco/skill/8b6f2996-218b-4939-a145-38f5d40547bf",  # orthoptics
    "http://data.europa.eu/esco/skill/f40c7c6f-92c6-4c60-a21b-a837904d14c2",  # osteopathy
    "http://data.europa.eu/esco/skill/05515233-5b76-481e-af0c-369142c2f86b",  # otorhinolaryngologic conditions
    "http://data.europa.eu/esco/skill/71f05755-74f0-4638-89fc-c14b3887a7cc",  # otorhinolaryngology
    "http://data.europa.eu/esco/skill/ad008df3-dcaf-45ee-8892-2319a3b66c98",  # oversee clinical information system activities
    "http://data.europa.eu/esco/skill/518339db-bdfb-4d12-8d76-c065a7ca4364",  # paediatric phlebotomy procedures
    "http://data.europa.eu/esco/skill/f18822b9-bc6b-4343-aa5a-f756cd4bf9dc",  # paediatric psychology
    "http://data.europa.eu/esco/skill/a3b513bc-8851-4496-afcc-ad5dac33abe7",  # paediatric surgery
    "http://data.europa.eu/esco/skill/c5a80bb0-31e6-4de0-868c-00a0f9b88b47",  # palliative care
    "http://data.europa.eu/esco/skill/bf7d73e7-381b-48f1-a115-6493f54e660b",  # palliative settings
    "http://data.europa.eu/esco/skill/4be3c34e-47ba-4881-ac74-8bd244e0b04c",  # participate in health personnel training
    "http://data.europa.eu/esco/skill/fb15ca73-68fb-41db-a235-0b61d7d9021e",  # participate in medical records' auditing activities
    "http://data.europa.eu/esco/skill/daaa5a52-1a02-4965-b7e0-d88bbfa79620",  # pass dental instruments
    "http://data.europa.eu/esco/skill/b2273cd7-3249-42b3-bc23-8f228b73f84d",  # pathological anatomy
    "http://data.europa.eu/esco/skill/0cfcc95d-9f60-481b-8f53-f11d0f53f06b",  # pathologies treated by acupuncture
    "http://data.europa.eu/esco/skill/2b1ce548-4e16-45fb-bfb2-f3141c8efe8d",  # patient autonomy
    "http://data.europa.eu/esco/skill/b394396b-fa83-4e35-b51c-789349f8c3d1",  # patient record storage
    "http://data.europa.eu/esco/skill/abeaad8b-649c-4215-aacd-bc7524a0e368",  # perform VATS
    "http://data.europa.eu/esco/skill/96585aab-fab8-4657-95c1-cafaa26f26f8",  # perform a prosthetic examination of the patient
    "http://data.europa.eu/esco/skill/1c218559-82fd-45f9-b2db-1734321b3edc",  # perform antepartum fetal monitoring
    "http://data.europa.eu/esco/skill/f022b5ff-8496-4722-a7a3-ef3c072f01f6",  # perform clinical coding procedures
    "http://data.europa.eu/esco/skill/fc879b9b-9f87-41e2-9a87-bd941a11dc4e",  # perform clinical neurophysiological examinations
    "http://data.europa.eu/esco/skill/3cc54d4c-294c-4672-81e6-f73116a11935",  # perform clinical research in radiography
    "http://data.europa.eu/esco/skill/8fced680-a4e4-4ecc-9999-3061ddc3583e",  # perform dental charting
    "http://data.europa.eu/esco/skill/972465ce-3f6a-45c2-9a79-98b9ce97bdd2",  # perform dental clinical examination
    "http://data.europa.eu/esco/skill/98def55f-bb18-40af-9169-4da208e1f4de",  # perform dental hygiene interventions
    "http://data.europa.eu/esco/skill/ed8fb417-50ba-4d3c-8525-1a7aef389d82",  # perform dental radiographs
    "http://data.europa.eu/esco/skill/6d4e180e-019f-417c-b6a6-69175c1f76d3",  # perform diagnostic imaging procedures
    "http://data.europa.eu/esco/skill/7d874411-d555-4320-8356-6f7715c15ef5",  # perform diagnostic testing for allergies
    "http://data.europa.eu/esco/skill/a9e0fece-3433-4aae-b204-dd0710142736",  # perform dosimetry measurements
    "http://data.europa.eu/esco/skill/5889c7dd-d33d-4cda-93d6-84b61577cc98",  # perform eye surgery
    "http://data.europa.eu/esco/skill/2a910a87-2253-404c-b75d-05af9b3363e3",  # perform forest diseases control
    "http://data.europa.eu/esco/skill/1d4975d3-3278-4a35-ab2f-92215876ae73",  # perform gynecological examination
    "http://data.europa.eu/esco/skill/777339f8-fe81-41af-b945-6c4922031119",  # perform health assessment autonomously
    "http://data.europa.eu/esco/skill/40cafbc8-07b8-432d-a9d3-f1cd7371af4b",  # perform image guidance in radiation therapy
    "http://data.europa.eu/esco/skill/e0b860ec-4193-45cc-8e0a-111e3e7bcb69",  # perform nuclear medicine procedures
    "http://data.europa.eu/esco/skill/ff82aa43-aef7-40fe-9d0e-2426e95b4417",  # perform nutrition analysis
    "http://data.europa.eu/esco/skill/ebddafd8-625b-42d2-ad05-e60f926dc0f5",  # perform on-treatment review
    "http://data.europa.eu/esco/skill/023e4b09-a193-4c2b-9009-f7dc9326a19b",  # perform oral health diagnosis
    "http://data.europa.eu/esco/skill/87c15b2e-6e80-4b3b-bbb4-8b0b0977b993",  # perform orthopaedic examinations
    "http://data.europa.eu/esco/skill/30a4d870-d6fc-4b78-80d5-5741322cc44d",  # perform patient activity analyses
    "http://data.europa.eu/esco/skill/76731933-dad3-4053-aba3-d3ed6160b580",  # perform pediatric surgery
    "http://data.europa.eu/esco/skill/60358919-aa4c-4fc4-b687-14597dbbc752",  # perform reconstructive microsurgery
    "http://data.europa.eu/esco/skill/d4b14482-e5c2-48a2-a3f6-f4ba37a6e588",  # perform reconstructive oral surgery
    "http://data.europa.eu/esco/skill/3a48fc82-f199-45eb-81d8-4ae250505009",  # perform reconstructive plastic surgery
    "http://data.europa.eu/esco/skill/78bac337-ed76-45b6-bd7f-621841c997c4",  # perform screening for infectious diseases
    "http://data.europa.eu/esco/skill/2c632ab6-5548-4af1-a026-92d655201156",  # perform skin surgery
    "http://data.europa.eu/esco/skill/f83cc89f-30a3-4674-a4ce-a1be2a3c0bd2",  # perform therapeutic drug monitoring
    "http://data.europa.eu/esco/skill/3fd9ab30-9000-431d-b772-8bd3bcb0b3e0",  # perform therapeutic musical repertoire
    "http://data.europa.eu/esco/skill/aec8ca21-4a5c-4ca6-ab60-939580010d39",  # perform therapy sessions
    "http://data.europa.eu/esco/skill/fe358ce4-bbe7-45d8-94e6-11a86a75dfab",  # perform vascular surgery therapeutic procedures
    "http://data.europa.eu/esco/skill/af851217-a577-401a-b7ed-887865e92951",  # perform vehicle diagnostic procedures
    "http://data.europa.eu/esco/skill/b8b5d6aa-6c28-4e06-a98b-8a8a4c245a8c",  # perform vision rehabilitation
    "http://data.europa.eu/esco/skill/2687dc6e-b245-477a-a115-7abeb7134b78",  # performance diagnosis
    "http://data.europa.eu/esco/skill/8168333b-8257-48f6-82c5-6b5128c21ecc",  # person centred care
    "http://data.europa.eu/esco/skill/94bbdb2d-b70e-4e42-8977-f4627b42a0a6",  # pharmaceutical processes
    "http://data.europa.eu/esco/skill/16b1f191-eafd-4821-a08a-9f0cc4e5a71a",  # pharmaceutical products
    "http://data.europa.eu/esco/skill/82a63a4a-b43b-420c-aa5f-92e6a85368fb",  # pharmacognosy
    "http://data.europa.eu/esco/skill/f00b56a7-0160-4af4-bb7c-e6ef02d06a4f",  # pharmacotherapy
    "http://data.europa.eu/esco/skill/af5e7f45-325f-4424-8724-5692d62caada",  # physical medicine
    "http://data.europa.eu/esco/skill/85c13cba-d555-429f-88cf-589b409fe978",  # physical science applied to paramedical practice
    "http://data.europa.eu/esco/skill/33a1b24a-3230-4e46-bffe-a3f45685f9fd",  # physiology of balance
    "http://data.europa.eu/esco/skill/3154e3b5-93d8-46c5-bb15-326b3be99d51",  # physiology of hearing
    "http://data.europa.eu/esco/skill/f4d1fce0-6d7f-4a5e-b317-2040b64758f2",  # physiotherapy
    "http://data.europa.eu/esco/skill/e7c47c8c-7110-4c56-bca1-f56a2c3ed11b",  # phytosanitary measures
    "http://data.europa.eu/esco/skill/493fb8bf-d880-4499-b374-b1ecb0df4b50",  # phytotherapy
    "http://data.europa.eu/esco/skill/2d1af56f-9771-4b80-a0e5-0f004cd15aa3",  # pilot boat for medical emergency services
    "http://data.europa.eu/esco/skill/04666ae0-ad33-41b2-8977-7121583799d3",  # place orders for orthopedic products
    "http://data.europa.eu/esco/skill/6d662b19-0aee-4cff-ab86-80f309b9bcb5",  # plan music therapy sessions
    "http://data.europa.eu/esco/skill/6acf652c-33b2-4e28-8f79-1e553f255229",  # plan nursing care
    "http://data.europa.eu/esco/skill/a47c1dc1-1a03-4803-8ede-f1492a0cfce5",  # plan patient menus
    "http://data.europa.eu/esco/skill/8baf47f3-322d-4270-b9ee-6ae76642dff7",  # planning principles for music therapy interventions
    "http://data.europa.eu/esco/skill/541fca97-cedf-4ab7-9ea6-4ed363cfd4a3",  # plastic surgery
    "http://data.europa.eu/esco/skill/fecf050a-4349-481c-9e8a-26a55d99dc79",  # play therapy
    "http://data.europa.eu/esco/skill/511baf74-fc73-4425-81d9-9c4a7b6207f8",  # podiatric diseases
    "http://data.europa.eu/esco/skill/fc8414cc-10ca-439f-ae04-db7bf3690d10",  # podiatric surgery
    "http://data.europa.eu/esco/skill/f61da4ef-5615-466c-908f-37851e615c96",  # polish dental prostheses
    "http://data.europa.eu/esco/skill/3654eff3-5056-4728-87ab-d9c0d34e589e",  # polish dental restorations
    "http://data.europa.eu/esco/skill/e2e398af-6449-48e7-9fd5-ebe202dd157f",  # position patients undergoing interventions
    "http://data.europa.eu/esco/skill/9244ef58-632a-4755-bb27-5336e325633a",  # positions for surgical procedures
    "http://data.europa.eu/esco/skill/ba1f42f2-da96-40d2-b052-7f92d5889b72",  # post-process medical images
    "http://data.europa.eu/esco/skill/5aff426c-323b-44ad-9d42-6be7a270a1c5",  # practice gestalt therapy
    "http://data.europa.eu/esco/skill/5b671d86-f1fa-4468-947c-374dc6cdf6b8",  # pregnancy
    "http://data.europa.eu/esco/skill/544ba15f-0719-45cf-bcf2-6453052e2647",  # prepare audiologist patients for assessments
    "http://data.europa.eu/esco/skill/0a8fb161-bf67-4dc0-9f65-266d0f717767",  # prepare dental instruments for sterilization
    "http://data.europa.eu/esco/skill/be5d0d1c-780c-49f9-a809-e72458e5be38",  # prepare doses of medication according to patient needs
    "http://data.europa.eu/esco/skill/1cd4dbed-77dc-435c-8fc5-c8f4eb740853",  # prepare for diagnostic imaging procedures
    "http://data.europa.eu/esco/skill/e8157b9e-d75a-4120-99ea-bf57c5cc2e63",  # prepare for nuclear medicine procedures
    "http://data.europa.eu/esco/skill/80fd3515-01bf-44ac-aa49-41e865296277",  # prepare health certificates for fishery products
    "http://data.europa.eu/esco/skill/5df8434d-0b7f-4627-8b13-5fd4ad296a76",  # prepare materials for dental procedures
    "http://data.europa.eu/esco/skill/dfccb2c7-3bbd-42bd-85ed-887ded1e6504",  # prepare patients for dental treatment
    "http://data.europa.eu/esco/skill/f94ccbcc-a818-4151-82ff-9440bf59b88c",  # prepare patients for imaging procedures
    "http://data.europa.eu/esco/skill/c77e8332-48db-456f-8948-c3eccfe038dd",  # prepare patients for surgery
    "http://data.europa.eu/esco/skill/1d0293a1-638f-4e0f-a4c1-4cb59e6e1a22",  # prepare promotional materials on nutritition
    "http://data.europa.eu/esco/skill/c1426b24-221f-4186-998a-9b32e2fc0c06",  # prepare radiopharmaceuticals
    "http://data.europa.eu/esco/skill/29859242-807e-4658-a4dc-3d53796f72c0",  # prepare treatment plan for art therapy
    "http://data.europa.eu/esco/skill/c33be9b2-a925-465c-bbbc-76694acd8b82",  # prescribe advanced nursing care
    "http://data.europa.eu/esco/skill/ac745bcf-7b2a-4f64-bd81-129c1d4c8699",  # prescribe corrective lenses
    "http://data.europa.eu/esco/skill/91695ae9-5236-4d68-af03-419dfec43b00",  # prescribe exercises
    "http://data.europa.eu/esco/skill/25619418-10ff-4fd1-af06-149a555447ed",  # prescribe exercises for controlled health conditions
    "http://data.europa.eu/esco/skill/674e8dd7-bb77-407c-8f77-c2dda956aa54",  # prescribe healthcare products
    "http://data.europa.eu/esco/skill/8eab4e4f-03f8-4a66-a830-ec4e5db43253",  # prescribe medication
    "http://data.europa.eu/esco/skill/093b43df-7bbf-46ed-8ddc-fad2368f2498",  # prescribe psychotherapeutic treatment
    "http://data.europa.eu/esco/skill/1e80fa2a-df90-461e-a531-727e4921c69c",  # prescribe tests for physiotherapy
    "http://data.europa.eu/esco/skill/834b0f0e-2fab-43d3-be21-63681d74b3f1",  # prescribe topical therapy
    "http://data.europa.eu/esco/skill/ba7a3c82-2339-434e-ba66-fa74e5a84202",  # prescribe treatment for musculoskeletal injuries
    "http://data.europa.eu/esco/skill/69a6df31-677e-4c84-aee9-24252bdd5df0",  # prescribe treatments related to surgical procedures
    "http://data.europa.eu/esco/skill/512702d5-e700-4ddf-b72d-9c41c23f8ec1",  # preserve fish samples for diagnosis
    "http://data.europa.eu/esco/skill/fca765cf-69ae-4023-aa0d-689a7d731d34",  # prevent communicable diseases' outbreaks
    "http://data.europa.eu/esco/skill/d85a0e92-8b31-4d7e-9cae-9e62d44cc273",  # principles of paramedic practice
    "http://data.europa.eu/esco/skill/f3c38c0f-eef5-443f-be68-14d74eaa695b",  # prioritise emergencies
    "http://data.europa.eu/esco/skill/3dfee9b9-e63c-43ac-88db-4925a41832c2",  # procure hospitality products
    "http://data.europa.eu/esco/skill/9a7cc3c2-b529-44a4-ab8e-f04fc91362e2",  # professional documentation in health care
    "http://data.europa.eu/esco/skill/9efc639c-712f-4857-acf9-ad311b7d69f3",  # promote balance between rest and activity
    "http://data.europa.eu/esco/skill/63e92f65-e70d-421e-94ac-40f944966161",  # promote ethical eating
    "http://data.europa.eu/esco/skill/6d23d9b2-3eb0-454b-bb1a-bb5b277c98b5",  # promote health in specialised care
    "http://data.europa.eu/esco/skill/3aa11722-1277-43a6-b9a8-8264032b578f",  # promote healthy fitness environment
    "http://data.europa.eu/esco/skill/988c06ea-7ab9-4ee4-a64b-9e93f2527c6d",  # promote healthy lifestyle
    "http://data.europa.eu/esco/skill/c634630b-210b-4da5-b0f3-894cc292d6e3",  # promote mental health
    "http://data.europa.eu/esco/skill/8813cd22-3831-457d-82b3-b197ba974ace",  # promote ocular health
    "http://data.europa.eu/esco/skill/f155b8be-f4f9-4236-b22a-a875ca6a3293",  # promote sport activities in public health
    "http://data.europa.eu/esco/skill/59f2dfec-ea06-4eb5-9e10-01578b2e8526",  # provide advanced clinical practice in physiotherapy
    "http://data.europa.eu/esco/skill/9d56d8d6-f542-4f69-a817-3fb92794a44c",  # provide advice to emergency callers
    "http://data.europa.eu/esco/skill/0e685cc5-df53-451f-b987-7fd6d7025447",  # provide anti-cancer medical treatment
    "http://data.europa.eu/esco/skill/24f980ba-b44f-4739-b563-205104c3190d",  # provide basic support to patients
    "http://data.europa.eu/esco/skill/95531758-6341-4217-a9c3-95f95382db52",  # provide care for a particular patient group
    "http://data.europa.eu/esco/skill/80892692-0400-4f82-8023-00574ecf1b16",  # provide chiropractic diagnosis
    "http://data.europa.eu/esco/skill/63e9ebb3-3089-4692-80ed-76b9026c52c7",  # provide chiropractic maternal healthcare
    "http://data.europa.eu/esco/skill/f2aa1495-e0f0-4bc0-bfb8-76273e93ef93",  # provide chiropractic paediatric healthcare
    "http://data.europa.eu/esco/skill/5fd64399-aff4-459e-8d78-510acf1abba1",  # provide clinical advice to team members
    "http://data.europa.eu/esco/skill/ddb1cb03-da18-43ff-89a0-184e24e5f809",  # provide clinical chiropractic neurology
    "http://data.europa.eu/esco/skill/2ccb197e-ce8d-4fca-bccf-f387e74b9f0a",  # provide clinical psychological assessment
    "http://data.europa.eu/esco/skill/e9d8829d-5835-4100-a541-5c28b860cfc6",  # provide clinical psychological expert opinions
    "http://data.europa.eu/esco/skill/5410f054-8e2b-4950-aa10-5f48107a68e7",  # provide clinical psychological support in crisis situations
    "http://data.europa.eu/esco/skill/848c6821-5578-4104-9060-f1bf75bb3a80",  # provide comprehensive care for patients with surgical conditions
    "http://data.europa.eu/esco/skill/90d7e643-1171-4e00-977f-de464d388b60",  # provide counselling on abortion
    "http://data.europa.eu/esco/skill/49921021-87b9-4561-ae30-cdba351fd770",  # provide dental administrative post-treatment patient services
    "http://data.europa.eu/esco/skill/cf19e34f-e168-47d5-a7d5-028d1fbfc75e",  # provide dietetic diagnosis
    "http://data.europa.eu/esco/skill/1cf9bfb6-ad70-4489-b309-0f67c22c27ad",  # provide directions in music therapy sessions
    "http://data.europa.eu/esco/skill/3c1ef982-b91a-47f7-9cab-0bb1b0d50283",  # provide early intervention therapy to infants
    "http://data.europa.eu/esco/skill/fe8d1b3e-795d-43fe-b8ac-441266a51c33",  # provide feedback on patient's communication style
    "http://data.europa.eu/esco/skill/284d8ebe-396a-4931-b044-1a30c4d1759a",  # provide flock medical treatment
    "http://data.europa.eu/esco/skill/fd4abe0c-4c20-424d-b8b7-b2e6c2ceb344",  # provide genetic counselling
    "http://data.europa.eu/esco/skill/8b2e3dac-8acc-4ef9-a3a1-4defb0cf1273",  # provide guidance on infectious disease
    "http://data.europa.eu/esco/skill/ead14c9a-9a19-4119-8303-5f5c78761c24",  # provide health counselling
    "http://data.europa.eu/esco/skill/1ae16f1c-a959-4164-8f8c-e8c1aaecf7d5",  # provide health psychological advice
    "http://data.europa.eu/esco/skill/fcfe276a-ee17-490b-b179-3ceba754eba7",  # provide health psychological analysis
    "http://data.europa.eu/esco/skill/e16a68b0-490f-4a1d-a9d1-afc08a21f1e7",  # provide health psychological concepts
    "http://data.europa.eu/esco/skill/cc8432ff-580c-4141-8008-73ef890d3827",  # provide health psychological diagnosis
    "http://data.europa.eu/esco/skill/dc721884-85c9-4cce-a34f-ecb1d67b129a",  # provide health psychological treatment advice
    "http://data.europa.eu/esco/skill/371f44ba-4a83-4726-89d1-cb527d7ced5c",  # provide healthcare services to patients in general medical practice
    "http://data.europa.eu/esco/skill/e77eab3f-ff23-4b93-9911-e6c86477f12d",  # provide healthcare services to patients in specialised medicine
    "http://data.europa.eu/esco/skill/6d6fb354-ae77-4fb0-80d3-e4e52270774a",  # provide information on the effects of physiotherapy
    "http://data.europa.eu/esco/skill/c8e42fdb-ac7f-4494-acea-f29561c19ab6",  # provide instruction in orthodontic procedures
    "http://data.europa.eu/esco/skill/758e8e0c-2406-460f-b33c-36b422e018bb",  # provide learning support in healthcare
    "http://data.europa.eu/esco/skill/7dd3640b-d224-45c8-a542-dad9e6e11c3a",  # provide legal information on medical devices
    "http://data.europa.eu/esco/skill/077fb5d5-a9a2-4e27-b1b0-fe3149ba3da0",  # provide medicines information
    "http://data.europa.eu/esco/skill/36c394b9-42c0-41a1-bba0-bf74e9c33ca2",  # provide neuromusculoskeletal therapy
    "http://data.europa.eu/esco/skill/f60f9710-7ed8-4deb-ac33-aeccb295bfe3",  # provide non-surgical treatment in cosmetic procedures
    "http://data.europa.eu/esco/skill/6063652e-22c4-472e-bb96-6e5ec1e7c5de",  # provide nursing advice on healthcare
    "http://data.europa.eu/esco/skill/0bb3792c-0a17-4e48-a8b3-5603bb12a660",  # provide nursing care in community settings
    "http://data.europa.eu/esco/skill/20b6a6ff-4c28-4eac-9fd5-8ea24b8c7cb9",  # provide osteopathic diagnosis
    "http://data.europa.eu/esco/skill/b469a01e-2d3c-4143-8af8-687630fb4ee5",  # provide palliative care
    "http://data.europa.eu/esco/skill/08f5c290-a81f-4614-89d2-bb5e81e82276",  # provide periodontal treatment
    "http://data.europa.eu/esco/skill/705ec490-d4e8-4792-a230-82182f53d14a",  # provide pharmaceutical advice
    "http://data.europa.eu/esco/skill/154c7027-53f6-4e52-96b9-32bdf949c389",  # provide physiotherapy diagnosis
    "http://data.europa.eu/esco/skill/2c108d0d-c489-4321-8bc4-992954a9faa4",  # provide pre-natal care
    "http://data.europa.eu/esco/skill/b459f803-ddbf-4a90-9419-fb92acf12e14",  # provide pregnancy termination care
    "http://data.europa.eu/esco/skill/362e01a8-3f99-4d1a-96f7-ce69f9f7e39f",  # provide protective equipment against infectious diseases
    "http://data.europa.eu/esco/skill/a9528a4e-1b25-4439-9b97-9df5795d4e10",  # provide psychological health assessment strategies
    "http://data.europa.eu/esco/skill/b6446f23-37fb-42b0-95d2-f9324767500a",  # provide psychological interventions to chronically ill persons
    "http://data.europa.eu/esco/skill/ca180ac5-3b49-438e-992b-57f2af49c1e3",  # provide specialist pharmaceutical advice
    "http://data.europa.eu/esco/skill/3c779d7e-5b6f-4edf-bd0f-ee87a4b3719a",  # provide specialist pharmaceutical care
    "http://data.europa.eu/esco/skill/fdbce708-dff6-44c8-bbe8-95800e7bbfd7",  # provide stabilisation care in emergency
    "http://data.europa.eu/esco/skill/efaef6b2-1435-436f-94b6-ead3bcf0db9c",  # provide strategies of differential diagnosis
    "http://data.europa.eu/esco/skill/81b6d428-028b-4bf5-89a2-5e5cb4a8c444",  # provide stroke rehabilitation services
    "http://data.europa.eu/esco/skill/2cb9cefd-5333-4893-ba47-9b38d13f7ec6",  # provide test results to medical staff
    "http://data.europa.eu/esco/skill/ff031994-dd71-4bb6-a351-1b9c83efa0d1",  # provide therapy of the visual system
    "http://data.europa.eu/esco/skill/c82f9319-cf46-4257-a8ce-542d0a7fed8f",  # provide treatment strategies for challenges to human health
    "http://data.europa.eu/esco/skill/0eb3807c-acdf-47fe-8853-32a29c7bba27",  # psychiatric diagnostics
    "http://data.europa.eu/esco/skill/27451cd6-67eb-4ed4-b27f-08c8d1ba60a5",  # psychological effects of war
    "http://data.europa.eu/esco/skill/ea28ce13-e620-4191-95c3-3e0f0f867834",  # psychological healthcare services
    "http://data.europa.eu/esco/skill/ea357ba5-3d11-441f-841c-7d85ff11dd9e",  # psychological measures in working with other health care professionals
    "http://data.europa.eu/esco/skill/40923b61-344c-43eb-a8b7-d2d8a7a73143",  # psychomotor therapy
    "http://data.europa.eu/esco/skill/c388229c-484d-42ec-ac28-ffad52020138",  # psychopathology
    "http://data.europa.eu/esco/skill/603c249b-ed35-457a-a1ea-f850e687fefe",  # psychopharmacology
    "http://data.europa.eu/esco/skill/c1750417-79c3-442d-844f-50d65fb812e9",  # radiological photography
    "http://data.europa.eu/esco/skill/932e60c4-118a-4280-8e49-38a16a0c73d0",  # radiological procedures
    "http://data.europa.eu/esco/skill/30281a0e-a82a-4d13-bd74-4b0fd9964e02",  # radiology
    "http://data.europa.eu/esco/skill/dd88bcb0-100a-4d48-896b-746c355fcd46",  # radiopharmaceuticals
    "http://data.europa.eu/esco/skill/47269d03-c3e5-47f6-90cf-5657fdcbdedc",  # radiotherapy
    "http://data.europa.eu/esco/skill/502c67a2-3fbf-49e3-bcb0-183aa10c81ad",  # receive patient referrals with eye conditions
    "http://data.europa.eu/esco/skill/aac5a97b-4062-4aad-9ee3-4ea54047aa08",  # recognise abnormalities on board
    "http://data.europa.eu/esco/skill/3bb15854-8428-4357-9c9c-c7dbe10e4145",  # recognise patients' reaction to therapy
    "http://data.europa.eu/esco/skill/8f342cc3-8541-42b2-b553-7a60c9a93244",  # recommend orthopedic goods to customers depending on their condition
    "http://data.europa.eu/esco/skill/342af3a1-4fdc-4ddc-898a-bb82a7f62efe",  # record healthcare users' progress related to treatment
    "http://data.europa.eu/esco/skill/eb9f8a48-4be4-434b-be9d-293ff5c07f97",  # refer healthcare users
    "http://data.europa.eu/esco/skill/d22ed03b-5385-4c53-b399-17bfec2b61f5",  # refer service users to community resources
    "http://data.europa.eu/esco/skill/e23c32a2-eff1-4d77-b2b0-724a3a600a95",  # refer social service users
    "http://data.europa.eu/esco/skill/04ba2e0a-a939-43ab-92fe-63f50b55c798",  # rehabilitate worn dentition
    "http://data.europa.eu/esco/skill/61ba0c31-a54e-49e9-9e9e-c2035d3f3e11",  # rehabilitation of all organ systems
    "http://data.europa.eu/esco/skill/3fe9d11d-eae3-4e89-82ef-bf2187808b32",  # reiki
    "http://data.europa.eu/esco/skill/ffef5eb3-a15e-47f5-8c2f-490516c16f6f",  # remediate healthcare user's occupational performance
    "http://data.europa.eu/esco/skill/095cf302-1542-49fa-92f9-b7f212edf1a1",  # renal diseases
    "http://data.europa.eu/esco/skill/b324bb7c-ad3e-4bca-9003-f5ebc5afa74f",  # repair dental instruments
    "http://data.europa.eu/esco/skill/f3e7f152-27f1-4f29-a0d6-40619927df88",  # repair orthopedic goods
    "http://data.europa.eu/esco/skill/fa3ad3cd-d0e5-45c5-9093-845d86af52be",  # report medication interaction to pharmacist
    "http://data.europa.eu/esco/skill/c904a021-876c-47cb-8e52-da2d1e45374f",  # report on radiological examinations
    "http://data.europa.eu/esco/skill/b6e05c04-46cb-48f9-8255-5b1145299a10",  # represent national interests
    "http://data.europa.eu/esco/skill/949ee0a9-d22b-4a56-bc7a-7ed35bf0b839",  # reproductive health
    "http://data.europa.eu/esco/skill/bd960649-0b5b-4a92-a4de-d00f4c4aa3a5",  # respiratory medicine
    "http://data.europa.eu/esco/skill/e35bfbda-2b8a-4d8e-9afb-8a1862703642",  # respiratory therapy
    "http://data.europa.eu/esco/skill/4d3541fa-3e71-4574-afa9-900ff6a2b33d",  # respond to healthcare users' extreme emotions
    "http://data.europa.eu/esco/skill/614e8df0-058b-4e3b-b26e-fae28977b8b0",  # respond to incidents in music therapy sessions
    "http://data.europa.eu/esco/skill/38549a8a-dda2-4a17-893f-a007f933de8d",  # response to health emergencies
    "http://data.europa.eu/esco/skill/2fda8877-c9e7-48c7-9a26-6db08edcf9dc",  # review music therapy treatment approaches
    "http://data.europa.eu/esco/skill/d5e9b47e-580f-41e7-bc6c-e7345566fcb4",  # review patient's medical data
    "http://data.europa.eu/esco/skill/8e9d6856-9ac9-4264-aa48-0ae6e1e36f75",  # rheumatology
    "http://data.europa.eu/esco/skill/2d6904db-9e16-42a5-bc12-c5acb8bfab18",  # safe management of medicines
    "http://data.europa.eu/esco/skill/d284d266-4307-4c6b-bcb5-df9008f0a701",  # scoop medicinal preparations
    "http://data.europa.eu/esco/skill/5fe3be12-9478-4327-80dd-d8378df5472a",  # screen patients for disease risk factors
    "http://data.europa.eu/esco/skill/b33e3c40-b3f2-4ba1-b7b5-3c062ad470e7",  # select immobilisation device for radiation therapy
    "http://data.europa.eu/esco/skill/70ad5bdf-dd44-44f3-ab07-4abddd6d78b0",  # select intraocular lenses for surgery
    "http://data.europa.eu/esco/skill/aaed82e5-b4cb-490c-85f9-509c75e6cbf0",  # sell orthopedic goods
    "http://data.europa.eu/esco/skill/bd770b66-679d-4304-a148-6b17e026a1cb",  # shiatsu
    "http://data.europa.eu/esco/skill/436b8f31-1a12-408a-be5f-a951942fbf92",  # simulation-based clinical education
    "http://data.europa.eu/esco/skill/82068fe6-183e-4396-9996-27d0152d713a",  # sociology applied to paramedical science
    "http://data.europa.eu/esco/skill/a32e7fb1-af9e-4c09-8ea7-72b7442e9cda",  # solve problems in healthcare
    "http://data.europa.eu/esco/skill/4db7e244-5360-4ba1-9470-96c1b1b924d8",  # somatic integrated modalities
    "http://data.europa.eu/esco/skill/99a09006-31f4-41d3-b3aa-feb2aeff730b",  # specialist nursing care
    "http://data.europa.eu/esco/skill/2a11d374-c3b9-4542-9349-b1f3844125bc",  # spine surgery
    "http://data.europa.eu/esco/skill/2ee3dfd7-fd74-42e8-b32d-5b727e6e929d",  # sterilise medical equipment
    "http://data.europa.eu/esco/skill/ae0a4a3f-5e5b-43d0-86cd-c3c0314bd7fe",  # stomatology
    "http://data.europa.eu/esco/skill/960e6f79-2606-4a45-8971-b74876cb584c",  # strive for nutritional improvement of food manufacturing
    "http://data.europa.eu/esco/skill/48ca61e4-9b68-445a-87a0-270472a8fd1d",  # supervise audiology team
    "http://data.europa.eu/esco/skill/7718ad50-18ab-45a6-9eda-91e7634e3b4b",  # supervise dental staff
    "http://data.europa.eu/esco/skill/8b9dc459-bb42-4c5d-8d5a-8cffd6a704c9",  # supervise dental technician staff
    "http://data.europa.eu/esco/skill/056f3e1e-ba27-4498-9fd1-c22ae04dbf3a",  # supervise medical office support workers
    "http://data.europa.eu/esco/skill/e6ec4da7-8c85-4e80-8660-075f36196a45",  # supervise medical residents
    "http://data.europa.eu/esco/skill/8e6b9b81-17fa-4a11-8e5b-01f1331e23f5",  # supervise orthoptic treatments
    "http://data.europa.eu/esco/skill/e394b68e-576e-48d3-9d8f-a7ead7dfb008",  # supervise pharmaceutical staff
    "http://data.europa.eu/esco/skill/a1ce519d-6aeb-4f54-955a-beef7f08f5f0",  # supervise physiotherapist assistants
    "http://data.europa.eu/esco/skill/debb3ae0-7e55-4a0a-bd35-4372df770dad",  # supervise speech and language team
    "http://data.europa.eu/esco/skill/c524d364-e818-44e0-800e-5963f42b07e5",  # support discharge from physiotherapy
    "http://data.europa.eu/esco/skill/eacac7e2-4e88-4bd3-9797-1dd1922cd10a",  # support individuals to adjust to physical disability
    "http://data.europa.eu/esco/skill/cb871f4d-d878-43f6-97a2-b334824146fd",  # support informed consent
    "http://data.europa.eu/esco/skill/beb7712f-5a8a-4a4d-b75c-e3165a3da7cd",  # support patients to understand their conditions
    "http://data.europa.eu/esco/skill/508f3b4c-799a-4742-b3ae-75f2ff11153d",  # surgery
    "http://data.europa.eu/esco/skill/3d395072-95d7-4706-986f-a7d29ddbd547",  # surgical asepsis
    "http://data.europa.eu/esco/skill/066ea964-3f3b-42f2-b6a6-38d0726dbcc1",  # surgical instruments
    "http://data.europa.eu/esco/skill/7a2c39c0-5fcd-4dad-82ec-8b02b4699779",  # tailor orthopaedic footwear
    "http://data.europa.eu/esco/skill/502ca51c-e818-4ec8-a1ae-026a2162beda",  # take and analyse blood pressure
    "http://data.europa.eu/esco/skill/8e5359c2-f928-4d91-92fe-f5d023e0c4df",  # take disease prevention measures
    "http://data.europa.eu/esco/skill/be1b93a1-dda7-436e-b291-7fe28ae9a450",  # take emergency measures in pregnancy
    "http://data.europa.eu/esco/skill/2832382f-fa74-439f-a85e-6ff2d03c9cd0",  # take pharmaceutical inventory
    "http://data.europa.eu/esco/skill/761fd66c-f138-4403-9588-c1b0b1e6b9db",  # take referrals for genetic testing
    "http://data.europa.eu/esco/skill/490b7aaf-f44d-4ea2-a2cb-d3e2c2f1938d",  # take samples during autopsy
    "http://data.europa.eu/esco/skill/f5b228a8-869c-4cfb-b5f6-daef86f395ef",  # teach dentistry
    "http://data.europa.eu/esco/skill/80220259-7c78-46e1-abb6-1ddb4af68e7a",  # teach medical laboratory technology principles
    "http://data.europa.eu/esco/skill/795f25e5-7989-4e60-9be7-8b1b686a1547",  # teach medical science
    "http://data.europa.eu/esco/skill/9437a218-22d2-4eb7-bc64-b4555eb4a95f",  # teach medicine
    "http://data.europa.eu/esco/skill/04e6f19b-6458-432f-9790-3979831a03bc",  # teach nursing principles
    "http://data.europa.eu/esco/skill/281be11b-c0a1-4948-8de5-0ba6cacb4296",  # teach pharmacy principles
    "http://data.europa.eu/esco/skill/d05c3cea-a40c-4fbc-922b-8fae7a77e48f",  # techniques of practice in art therapy
    "http://data.europa.eu/esco/skill/ace3fb56-5e3d-445b-a752-66b03e494076",  # test accuracy of surgical instruments
    "http://data.europa.eu/esco/skill/1f93c055-43a9-4593-a8c7-4cde2ebf2081",  # test dental instruments
    "http://data.europa.eu/esco/skill/6b6c1537-58c1-45e1-b4e4-f5193fb0a6dc",  # test medicinal products
    "http://data.europa.eu/esco/skill/65825c90-dd02-4533-8192-9195c18e1676",  # test pharmaceutical process
    "http://data.europa.eu/esco/skill/34bc01ed-dd78-49c7-bcfb-c17bb66688b5",  # test power electronics
    "http://data.europa.eu/esco/skill/325e8546-a5bb-4bbe-be43-07df4cd2970e",  # test visual acuity
    "http://data.europa.eu/esco/skill/468fee76-4930-4b65-8bd3-d64f1a7e7485",  # theory of art therapy
    "http://data.europa.eu/esco/skill/8f5d6a1b-32fa-4c3f-b3d6-5f070d2e0f74",  # therapy in health care
    "http://data.europa.eu/esco/skill/a501695e-a054-409c-9456-75678b795245",  # thoracic surgery
    "http://data.europa.eu/esco/skill/f2af6651-a600-4324-bd90-b22cbcd67068",  # tissue cytogenetics
    "http://data.europa.eu/esco/skill/26f0eeee-512b-4357-84f7-17d11b16007e",  # traditional Chinese medicine
    "http://data.europa.eu/esco/skill/3bee464c-bf7c-47c9-b33b-0668d201a387",  # train dental technician staff
    "http://data.europa.eu/esco/skill/e3fbd312-a4b2-4bfb-a589-be28f134f1c1",  # train medical staff on nutrition
    "http://data.europa.eu/esco/skill/5bda2af8-298a-476b-adcb-2bb95226de10",  # transcribe medical data
    "http://data.europa.eu/esco/skill/d70701ca-d3be-44cb-963e-8e7142555144",  # transfer medical information
    "http://data.europa.eu/esco/skill/949c119b-3433-439f-8ca9-1a9ce04b696d",  # transfer patients
    "http://data.europa.eu/esco/skill/64cb2785-974b-4aa3-818a-0310602185cb",  # transfer patients to and from ambulance vehicles
    "http://data.europa.eu/esco/skill/e180c13d-7762-4e5c-b187-91df6fddebdd",  # transport allocated patients
    "http://data.europa.eu/esco/skill/ae04aae5-968e-4b05-ae3a-a38d61964528",  # treat exposure of dental pulp
    "http://data.europa.eu/esco/skill/c2aa438c-4f6d-41d4-8146-f899dfb4d1f1",  # treat medical conditions of elderly people
    "http://data.europa.eu/esco/skill/b569f765-86f6-44af-89ca-aed6e4f6be7d",  # treat neurological disorders
    "http://data.europa.eu/esco/skill/5bbe85bd-6210-49bd-8c7a-6bf6329df211",  # treat patients' nails
    "http://data.europa.eu/esco/skill/1273b436-800b-49f5-91ad-82e22f5ebe57",  # treat snoring problems
    "http://data.europa.eu/esco/skill/d2e66c64-ee69-4854-8978-b6d1210532e1",  # treat speech disorders
    "http://data.europa.eu/esco/skill/415a2d8e-9923-4ace-818b-37cee1f5096a",  # treat swallowing disorders
    "http://data.europa.eu/esco/skill/24e3d6ad-3357-4c6e-af8d-909f0e22f1bf",  # treat tooth decay
    "http://data.europa.eu/esco/skill/318b9d99-b9ed-49e4-9cd0-2eba6e88dbf4",  # treatment of strabismus
    "http://data.europa.eu/esco/skill/e704d860-6f06-401e-abb3-a7fb959c046f",  # triage clients
    "http://data.europa.eu/esco/skill/32fcad69-381e-43cb-aebc-94f51ea15bab",  # triage clients for physiotherapy
    "http://data.europa.eu/esco/skill/7ff46b5b-bdbe-4904-95b5-cb1b2e62a77f",  # tropical medicine
    "http://data.europa.eu/esco/skill/f88d8667-d476-43bb-980f-2dbd01ae00cf",  # types of audiological equipment
    "http://data.europa.eu/esco/skill/db706041-f830-4799-9b11-c75ce2178e03",  # types of music therapies
    "http://data.europa.eu/esco/skill/d5e57d53-2346-42d0-89b1-2ea10248384c",  # types of psychotherapy sessions
    "http://data.europa.eu/esco/skill/6a1092f5-e5f6-4f34-a5b4-64b350104987",  # types of spa
    "http://data.europa.eu/esco/skill/0c8c1e58-1c48-4efc-9359-9a28f803c52d",  # undertake clinical audit
    "http://data.europa.eu/esco/skill/7723ca49-5c27-41c7-a8c1-359c13c40164",  # undertake clinical chiropractic research
    "http://data.europa.eu/esco/skill/b9aa41a9-636f-49a8-ac9f-24fc18de07c2",  # undertake genetic risk assessment
    "http://data.europa.eu/esco/skill/721419a7-f1b6-454c-80f4-2a84ad90dd33",  # undertake healthcare examination
    "http://data.europa.eu/esco/skill/61844a55-4103-4bf2-afcf-08e4ee120928",  # urogynaecology
    "http://data.europa.eu/esco/skill/9d5e2143-08db-44d6-83d3-12c87dc23586",  # urology
    "http://data.europa.eu/esco/skill/371b386d-128f-4484-a6d7-fee0d5781314",  # use art in a therapeutic setting
    "http://data.europa.eu/esco/skill/5b264a14-d4db-4352-9278-fbb63c5ebed4",  # use automotive diagnostic equipment
    "http://data.europa.eu/esco/skill/0f551181-e1af-47e2-b2d8-ff9f4e011ecd",  # use clinical assessment techniques
    "http://data.europa.eu/esco/skill/87a708d8-a14d-42ce-8f03-c8a199f999d5",  # use clinical reasoning
    "http://data.europa.eu/esco/skill/64ab52f5-9200-45a3-a127-679b487c6415",  # use computer programs to improve patients' skills
    "http://data.europa.eu/esco/skill/16636767-c215-4cf0-b126-e144fea20926",  # use e-health and mobile health technologies
    "http://data.europa.eu/esco/skill/a46743b7-ff8c-49b6-99f7-7fa5bc241771",  # use electronic health records in nursing
    "http://data.europa.eu/esco/skill/53141450-2fa9-4890-a64e-7ffd4e1144be",  # use electronic health records management system
    "http://data.europa.eu/esco/skill/3592e67f-fff1-4a62-9f4e-96edcfe10152",  # use equine dental equipment
    "http://data.europa.eu/esco/skill/09e8e770-b467-4fba-80dd-7e896ada0d5e",  # use laser therapy for skin conditions
    "http://data.europa.eu/esco/skill/e87cec90-d1c0-4e87-8cde-1c518bcfab0d",  # use music according to the needs of patients
    "http://data.europa.eu/esco/skill/6446c74f-17df-422b-8feb-a1c88fdc5e4c",  # use nuclear medicine techniques
    "http://data.europa.eu/esco/skill/ea57d35d-cdb2-42cf-a2aa-1b23ae39be32",  # use obstetric sonography
    "http://data.europa.eu/esco/skill/e7be825a-1fba-4da1-ace9-d1ca8e7875ea",  # use photodynamic therapy for cancer
    "http://data.europa.eu/esco/skill/8ad984cf-6506-42ee-8d15-0ac571be0354",  # use psychoeducation
    "http://data.europa.eu/esco/skill/d7d53919-5313-4f23-a701-d12f86c03a60",  # use resource-efficient technologies in hospitality
    "http://data.europa.eu/esco/skill/e54dc9c5-0f7f-4503-9776-efff47902602",  # use techniques to increase patients' motivation
    "http://data.europa.eu/esco/skill/dff39206-7ace-4d63-acb8-b72080b3ccc5",  # use therapeutic communication techniques
    "http://data.europa.eu/esco/skill/75719644-f285-4060-b42b-9ed9c4a70375",  # validate biomedical analysis results
    "http://data.europa.eu/esco/skill/63048464-d2b1-42cd-9aed-9a6c6b0dc349",  # vascular surgery
    "http://data.europa.eu/esco/skill/ef250dbf-2f98-4895-8e4b-fdc804e71555",  # venereology
    "http://data.europa.eu/esco/skill/84a67aa9-1d83-4122-a381-cef8c770c8db",  # vocational rehabilitation
    "http://data.europa.eu/esco/skill/5e46cbfd-aa51-4880-a481-31cb769ae3dd",  # vojta therapy
    "http://data.europa.eu/esco/skill/8c8da904-cdb3-47d9-bfbf-15ade747d9ec",  # work in a hospitality team
    "http://data.europa.eu/esco/skill/eba85523-6ad2-4cd9-9b27-a0b6a39b8cfa",  # work in multidisciplinary health teams
    "http://data.europa.eu/esco/skill/90cf93e8-5714-4be9-8fc8-c9e9f68e6c6d",  # work on psychosomatic issues
    "http://data.europa.eu/esco/skill/35f1f02e-f1b9-44a2-92d3-032a16fe586e",  # work with healthcare users under medication
    "http://data.europa.eu/esco/skill/d94cdb45-ce0c-4e1e-8149-1998127f627c",  # work with healthcare users' social network
    "http://data.europa.eu/esco/skill/bccafecc-4d80-43d3-8c9f-aef382c3926f",  # work with nursing staff
    "http://data.europa.eu/esco/skill/6042ba76-e5c9-4b64-b61d-cc96be8dc562",  # wound closure techniques
    "http://data.europa.eu/esco/skill/ef69c0d3-0203-4de5-848f-9329c7fe8440",  # write prescriptions for medication in dentistry
    "http://data.europa.eu/esco/skill/7cb8cb58-aae4-4625-9e8c-744560474241",  # write reports on emergency cases
    "http://data.europa.eu/esco/skill/f40f94f2-1d6d-47db-8005-11e0d7cc8d2e",  # zoonotic diseases
]))
