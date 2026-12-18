"""Generate two static, self-contained editions of the TPM 2.0 Atlas."""
from pathlib import Path
from html import escape as esc
from hashlib import sha256
ROOT = Path(__file__).resolve().parent

refs={
'lib':('TCG · TPM 2.0 Library','https://www.trustedcomputinggroup.org/resources/documents/tpm-library-specification'),
'ek':('TCG · EK Credential Profile','https://www.trustedcomputinggroup.org/resources/documents/http-trustedcomputinggroup-org-wp-content-uploads-tcg-ek-credential-profile'),
'ms':('Microsoft · TPM fundamentals','https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/tpm-fundamentals'),
'key':('Microsoft · Key attestation','https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/tpm-key-attestation'),
'linux':('Linux · TPM security','https://www.kernel.org/doc/html/latest/security/tpm/tpm-security.html'),
'pcr':('UAPI · Linux PCR registry','https://uapi-group.org/specifications/specs/linux_tpm_pcr_registry/'),
'rats':('IETF · RFC 9334','https://www.rfc-editor.org/rfc/rfc9334.html'),
'riv':('IETF · RFC 9683','https://www.rfc-editor.org/rfc/rfc9683.html'),
'qemu':('QEMU · TPM device','https://www.qemu.org/docs/master/specs/tpm.html'),
'libvirt':('libvirt · TPM device','https://libvirt.org/formatdomain.html#tpm-device'),
'azure':('Azure · Confidential VM vTPM','https://learn.microsoft.com/en-us/azure/confidential-computing/virtual-tpms-in-azure-confidential-vm'),
'sw':('swtpm · Emulator','https://github.com/stefanberger/swtpm')}
for tool in 'makecredential activatecredential createak quote checkquote pcrread pcrextend eventlog policypcr'.split():
    refs[tool]=('tpm2_'+tool,'https://tpm2-tools.readthedocs.io/en/latest/man/tpm2_'+tool+'.1/')
def asset(name):
    return name+'?v='+sha256((ROOT/name).read_bytes()).hexdigest()[:12]

def render(zh):
    def t(en,cn):return cn if zh else en
    def p(*lines):return ''.join('<p>'+esc(line)+'</p>' for line in lines)
    def h(s):return '<h3>'+esc(s)+'</h3>'
    def note(a,b):return f'<aside><b>{esc(a)}</b>{p(b)}</aside>'
    def flow(title,*steps):
        return '<figure><figcaption>'+esc(title)+'</figcaption><ol class="flow">'+''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a,b in steps)+'</ol></figure>'
    def table(cols,*rows):
        return '<div class="gridtable"><table><thead><tr>'+''.join(f'<th scope="col">{esc(x)}</th>' for x in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<th scope="row">{esc(v)}</th>' if not i else f'<td data-col="{esc(cols[i])}">{esc(v)}</td>' for i,v in enumerate(row))+'</tr>' for row in rows)+'</tbody></table></div>'
    chapters=[]
    def chapter(key,short,long,body,links):
        n=f'{len(chapters)+1:02}'
        sources=''.join(f'<a href="{esc(refs[k][1])}" target="_blank" rel="noopener noreferrer">{esc(refs[k][0])} ↗</a>' for k in links.split())
        chapters.append((key,short,n,f'<section id="{key}"><div class="kicker">{n} / {short}</div><h2>{long}</h2>{body}<div class="refs">{sources}</div></section>'))

    def code(text):return '<pre><code>'+esc(text)+'</code></pre>'
    def seq(title,*rows):
        text=''.join(f'<li><b>{esc(a)}</b><span>{arrow}</span><b>{esc(b)}</b><p>{esc(d)}</p></li>' for a,arrow,b,d in rows)
        return f'<figure><figcaption>{title}</figcaption><ol class="seq">{text}</ol></figure>'
    dev=t('Device','设备端')
    srv=t('Verifier','验证端')
    b=p(t('A server asks a laptop for its boot state before releasing a volume key. A screenshot of a green check is easy to copy. Instead, the laptop can ask a Trusted Platform Module (TPM) to sign a fresh challenge together with a digest of its measurements. The server still needs to recognize the signer and know which measurements it accepts.',
        '假设服务器要先确认一台笔记本的启动状态，再发放卷密钥。发一张“启动正常”的截图很容易被复制。更可靠的做法是让可信平台模块（Trusted Platform Module，TPM）把本次挑战和度量结果一起签名。服务器还需要认得这把签名密钥，并且知道什么样的度量结果可以接受。'))
    b+=flow(t('Three operations inside the TPM, one decision outside','TPM 内的三项操作，TPM 外的一次决策'),
        (t('Protect','保护密钥'),t('An authorization policy controls key use.','授权策略规定密钥何时可用。')),
        (t('Extend','累积度量'),t('Fold a supplied digest into a register.','将外部提供的摘要累积到寄存器。')),
        ('Quote',t('Sign a structured report with a challenge.','签发包含挑战的结构化报告。')),
        (t('Appraise','判断状态'),t('A verifier applies its own reference policy.','验证方按自己的参考策略作判断。')))
    b+=table([t('Capability','功能'),t('Commands / objects','命令与对象'),t('Example and limit','例子与边界')],
        (t('Key protection','密钥保护'),'CreatePrimary · Create · Load · Sign',t('Keep a signing key non-duplicable. A caller that satisfies its policy can still request signatures.','可限制签名密钥不能复制，但满足策略的调用者仍可请求签名。')),
        (t('Sealing','密封'),'PolicyPCR · Unseal',t('Protect a small unlock secret, not an entire disk. Bulk encryption runs outside the TPM.','保护一小段解锁秘密，而非把整块磁盘送入 TPM 加密。')),
        (t('Integrity','完整性'),'PCR_Extend · PCR_Read · Quote',t('Firmware or the OS measures the code. The TPM cannot tell whether a supplied digest describes what really ran.','固件或 OS 负责测量。TPM 无法自行判断输入摘要是否忠实反映实际执行的代码。')),
        (t('Persistent state','持久状态'),'NV_DefineSpace · NV_Increment',t('A protected NV counter can support rollback policy. Index deletion, reprovisioning and vTPM snapshots must also be controlled.','受保护的 NV 计数器可参与防回滚。还要限制索引删除、重新配置和虚拟机快照回退。')),
        (t('Cryptographic services','密码服务'),'GetRandom · HMAC · GetCapability',t('Inspect supported algorithms and limits; implementations need not offer identical capabilities.','先查询算法与资源上限，不同实现能力可能不同。')))
    b+=note(t('Verification and measurement are complementary','验证与度量各有分工'),t('Secure Boot decides whether the next image may run. Measured boot records evidence about the path taken. A signature on a measurement alone does not mean that the path is approved.',
        '安全启动决定下一段镜像能否运行；度量启动记录走过的路径。度量结果有签名，并不表示这条路径已经获准。'))
    b+=f'<a class="related" href="../secure-boot-atlas/{t("index.html","index.zh.html")}">{t("From silicon to Secure Boot","延伸阅读：从芯片到安全启动")} ↗</a>'
    chapter('intro',t('TPM functions','TPM 的功能'),t('What can a machine prove?','一台机器能证明什么？'),b,'ms lib linux')

    b=p(t('Think of a TPM object as a public description plus a protected sensitive part. TPM 2.0 groups objects under hierarchies. A hierarchy seed and a primary template can reproduce a primary key under the same conditions. A reset of the relevant seed breaks that assumption.',
        '理解 TPM 对象，可以从两部分入手：公开的描述和受保护的敏感部分。TPM 2.0 用层级组织对象。在相同条件下，相同层级种子和主对象模板可重新派生相同的主密钥；若相应种子改变，这个前提就不再成立。'))
    b+=table([t('Hierarchy','层级'),t('Typical use','常见用途'),t('What changes its meaning?','理解要点')],
        ('Endorsement',t('Endorsement Key (EK)','背书密钥 EK'),t('A credential can bind a public EK to a manufacturer or service. Template and algorithm matter.','凭据可将 EK 公钥与制造商或服务方绑定。须核对模板和算法。')),
        ('Storage / Owner',t('Storage Root Key (SRK)','存储根密钥 SRK'),t('A storage parent protects child objects. Wrapped blobs may live on disk.','存储父密钥保护子对象，封装后的对象可存放在磁盘。')),
        ('Platform',t('Platform administration','平台管理'),t('Usually controlled by platform firmware, distinct from the OS owner.','一般由平台固件管理，不等于 OS 所有者。')),
        ('Null',t('Temporary objects','临时对象'),t('The null seed changes on TPM Reset. Do not build a long-lived identity on it.','空层级种子在 TPM Reset 时改变，不用于长期身份。')))
    b+=flow(t('A sealed unlock secret · one possible local policy','密封解锁秘密 · 一种本地策略'),
        ('PolicyPCR',t('Compute the expected policy digest in a trial session.','用试算会话计算预期策略摘要。')),
        ('Create',t('Set authPolicy on a sealed object; avoid a password-only bypass path.','把策略写入密封对象，避免留下单靠口令即可使用的授权路径。')),
        ('Load',t('Load under the correct parent and satisfy the real policy session.','用原父对象加载，在真实策略会话中满足条件。')),
        ('Unseal',t('Recover a small secret if authorized. Protect the receiving process too.','获准后取回秘密，还要保护接收秘密的进程。')))
    b+=p(t('A transient handle is a runtime reference; a persistent handle keeps an object addressable across restarts. A context file is not a permanent private key backup. Before a firmware upgrade, test recovery and an approved way to update the policy, such as PolicyAuthorize with a protected policy signer.',
        '瞬态句柄是运行时引用，持久句柄让对象在重启后仍可被寻址。上下文文件并不是永久的私钥备份。升级固件前应验证恢复路径，以及策略如何获准更新，例如用受保护的策略签发者配合 PolicyAuthorize。'))
    chapter('objects',t('Objects & sealing','对象与密封'),t('Where does a TPM key live?','TPM 密钥放在哪里？'),b,'lib policypcr linux')

    b=table([t('Identity','身份材料'),t('Purpose','用途'),t('Not the same as…','不要混淆')],
        ('EK',t('A typical restricted decryption key used in credential activation. Its private part stays protected.','典型 EK 是受限解密密钥，用于凭据激活，私有部分受 TPM 保护。'),t('Not the routine Quote signer. A TPM may support multiple EK templates.','通常不直接签 Quote。一个 TPM 可以支持多种 EK 模板。')),
        ('EK cert',t('An issuer signs a certificate containing the EK public key. Check trust anchors, profile, status and key equality.','签发者签署含 EK 公钥的证书。检查信任锚、证书规范、状态和公钥一致性。'),t('A self-reported public key does not prove hardware provenance.','设备自行上传的公钥不能证明硬件来源。')),
        ('AK',t('An attestation key signs TPM-generated structures. Register its public area and permitted attributes.','证明密钥对 TPM 生成的结构签名。注册时要核对公有区和属性。'),t('The EK does not normally issue the AK certificate. A registrar can certify or pin the AK.','通常并非由 EK 签发 AK 证书。注册服务可签证书或固定 AK 公钥。')),
        ('Name',t('Identifies the public area, including attributes and authorization policy.','标识包括对象属性和授权策略在内的公有区。'),t('Neither a slot number nor just the public key’s PEM fingerprint.','不是槽号，也不只是 PEM 公钥的指纹。')))
    b+=h(t('Why hash more than the public key?','为什么不能只哈希公钥？'))
    b+=code('Name = nameAlg_ID ‖ H_nameAlg(marshal(TPMT_PUBLIC))\nSHA-256: 00 0b ‖ 32-byte digest')
    b+=p(t('For this SHA-256 AK, hash the wire encoding of TPMT_PUBLIC, not the outer TPM2B_PUBLIC length. The verifier checks restricted and sign, rejects decrypt, and checks fixedTPM, fixedParent and sensitiveDataOrigin for this profile. It must compute the Name itself. Otherwise it could challenge one object but register another.',
        '本例 AK 使用 SHA-256。参与哈希的是 TPMT_PUBLIC 的线格式，不含 TPM2B_PUBLIC 外层长度。验证端按本例模板检查 restricted、sign，排除 decrypt，并检查 fixedTPM、fixedParent 和 sensitiveDataOrigin。Name 必须自行计算，否则可能挑战的是一个对象，登记的却是另一个。'),
        t('An AK can be rotated per tenant to limit correlation. Keeping the EK out of routine Quote requests reduces exposure of a stable identifier. Deactivate the old registration on replacement or decommissioning.',
        '不同租户可分别使用和轮换 AK，减少身份关联。日常证明无需每次发送长期 EK。换机或退役时要停用旧注册记录。'))
    chapter('keys','EK / AK / Name',t('Who vouched for the signing key?','谁为证明密钥背书？'),b,'ek lib key createak')

    b=p(t('Local provisioning makes the TPM usable. Remote enrollment lets a service decide which AK to trust for a particular asset. These are different operations. Assume the registrar already trusts an EK certificate chain or a public EK fingerprint recorded during controlled provisioning.',
        '本地配置让 TPM 可以使用；远端注册让服务知道某台资产应该使用哪把 AK。两者不是一回事。以下假设注册方已经信任 EK 证书链，或持有受控交付时独立记录的 EK 公钥指纹。'))
    b+=seq(t('Credential activation · the secret moves once','凭据激活 · 一次性秘密如何流转'),
        (dev,'→',srv,t('01  Send EK evidence, AK public area and asset identifier over an authenticated channel.','01  通过认证通道发送 EK 证明材料、AK 公有区和资产标识。')),
        (dev,'←',srv,t('02  Verify EK and AK profile. Choose random S. MakeCredential(EKpub, S, NameAK) creates a credential blob and encrypted secret. Return both.','02  验证 EK 和 AK 模板，生成随机 S。MakeCredential(EKpub, S, NameAK) 产生凭据包和加密秘密，将两者发给设备。')),
        (dev,'→',srv,t('03  ActivateCredential uses the EK and the named AK under their authorizations. Return a proof of S bound to the enrollment session.','03  设备满足 EK 与指定 AK 的授权条件，用 ActivateCredential 恢复 S，返回与本次注册绑定的持有证明。')),
        (dev,'←',srv,t('04  Check the proof, consume S and bind this asset to the approved AK, tenant and policy version. Return enrollment status.','04  验证证明、作废 S，把资产与获准 AK、租户及策略版本绑定，返回注册结果。')))
    b+=p(t('For an RSA EK, the credential maker protects a seed with the EK public key. Keys derived from that seed protect the credential and bind it to the object Name. Activation needs the matching EK and named object in the same TPM. This establishes a relationship between keys, not an approved boot state or physical proximity to the requester.',
        '以 RSA EK 为例，制证方用 EK 公钥保护一个种子，由种子派生密钥来保护凭据，并将凭据绑定到对象 Name。激活要求匹配的 EK 和指定对象位于同一 TPM。这说明了两把密钥的关系，不代表启动状态合规，也不单独证明 TPM 就在请求方身边。'))
    b+=note(t('Do not bootstrap trust from the same untrusted request','不要用同一份未验证请求建立信任'),t('If the registrar accepts any submitted EK, a software emulator can pass activation. Separately authenticate the device and tenant, enforce challenge expiry and rate limits, and bind enrollment and later requests to their intended channels.',
        '若注册方对上传的 EK 照单全收，软件模拟器也能激活。还要独立核验设备和租户，限制挑战有效期与频率，并把注册和后续请求绑定到各自的通信通道。'))
    chapter('enroll',t('Enrollment','TPM 注册'),t('Register an AK without exporting private keys','不导出私钥，怎样注册 AK？'),b,'makecredential activatecredential ek riv')

    b=p(t('A Platform Configuration Register holds a running commitment, not a list of files. A bank is a set of PCRs using one hash algorithm. SHA-256 PCR 7 and SHA-1 PCR 7 are different registers. An extend combines the previous value with the supplied event digest in that order.',
        '平台配置寄存器（Platform Configuration Register，PCR）保存的是累积摘要，而不是文件列表。使用同一种哈希算法的一组 PCR 称为一个 Bank。SHA-256 的 PCR 7 和 SHA-1 的 PCR 7 是不同的寄存器。扩展（Extend）按顺序拼接旧值与输入的事件摘要，再进行哈希。'))
    b+=code('d₁ = H(event₁)          d₂ = H(event₂)\nP₁ = H(P₀ ‖ d₁)         P₂ = H(P₁ ‖ d₂)\nP₂ = H(H(P₀ ‖ d₁) ‖ d₂)')
    b+=p(t('Here ‖ joins raw bytes, not printed hex strings. Initial values and reset rights depend on the platform, startup locality and PCR class. This exercise starts an emulator’s SHA-256 PCR 16 at 32 zero bytes. It does not reset a physical TPM.',
        '这里的 ‖ 拼接原始字节，不是十六进制字符串。初值和重置权限取决于平台、启动 Locality 和 PCR 类型。下方以模拟器 SHA-256 PCR 16 的 32 字节全零初值演示，不会重置物理 TPM。'))
    b+=f"""<div class="lab" hidden><fieldset><legend>{t('PCR 16 · edit a byte or change the order','PCR 16 · 改一个字节，或交换顺序')}</legend>
    <label>{t('Event A','事件 A')}<input value="boot:v1" maxlength="128" spellcheck="false"></label>
    <label>{t('Event B','事件 B')}<input value="extra" maxlength="128" spellcheck="false"></label></fieldset>
    <div class="actions"><button type="button">{t('Swap A and B','交换 A 和 B')} ⇄</button><button type="button">{t('Reset','重置')} ↺</button></div>
    <div class="hashes" aria-live="polite"></div>
    <small>{t('UTF-8 · no trailing newline · computed locally with Web Crypto','UTF-8 编码，不含末尾换行，使用浏览器 Web Crypto 本地计算')}</small></div>"""
    b+=h(t('PCR index map · a PC and Linux example','PCR 编号地图 · 以 PC 与 Linux 为例'))
    b+=table([t('Index','编号'),t('Common writer / input','常见写入者与输入'),t('How to interpret it','如何解读')],
        ('0 / 1',t('Core firmware code / platform configuration','核心固件代码 / 平台配置'),t('A firmware update and a settings change can affect different PCRs.','固件升级和设置变更可能影响不同 PCR。')),
        ('2 / 3',t('Option ROMs / extension configuration','扩展固件代码 / 扩展设备配置'),t('Check add-in devices as well as the main board.','主板之外还要看扩展卡。')),
        ('4 / 5',t('Boot applications / partition information','启动应用 / 分区信息'),t('Look for a replaced EFI loader or changed GPT.','检查 EFI 加载器替换或 GPT 变化。')),
        ('6 / 7',t('Platform-specific events / Secure Boot policy and authorities','平台特定事件 / 安全启动策略与授权来源'),t('PCR 7 is not an on/off bit. Different trusted databases and signer paths can produce different values.','PCR 7 不是布尔开关。信任数据库与签发路径不同都可能改变它。')),
        ('8 / 9',t('GRUB commands / files, Linux initrd measurements','GRUB 命令 / 文件及 Linux initrd 度量'),t('Which inputs arrive here depends on the loader and initrd delivery path.','实际内容取决于引导器和 initrd 交付路径。')),
        ('10',t('Linux IMA runtime measurements','Linux IMA 运行时度量'),t('Can keep changing after startup; request the matching IMA log.','开机后还会变化，需匹配 IMA 日志。')),
        ('11 / 12',t('systemd-stub UKI sections and boot phases / parameters and add-ons','systemd-stub 的 UKI 各段与启动阶段 / 参数与附加项'),t('Boot phases can extend PCR 11 even without an image change.','即使镜像相同，启动阶段推进也可能继续扩展 PCR 11。')),
        ('13 / 14',t('systemd extension images / shim MOK-related policy','systemd 扩展镜像 / shim 的 MOK 相关策略'),t('Follow the actual loader and version. These are not universal hardware definitions.','需对照实际加载器及版本，并非硬件统一规定。')),
        ('15 / 16',t('OS-defined use / debugging','操作系统自定义 / 调试'),t('Use PCR 16 only in the disposable lab here, never as sole production evidence.','本例只在一次性实验环境使用 PCR 16，不能作为生产环境的唯一证据。')),
        ('17–22 / 23',t('Dynamic root of trust / application use','动态信任根 / 应用使用'),t('Dynamic launch uses special reset and locality rules. Check the platform profile.','动态启动有特殊的重置及 Locality 要求，需核对平台配置。')))
    b+=h(t('The event log explains the number','事件日志为摘要提供解释'))
    b+=p(t('Replay the correct bank from its defined initial state. Process matching events in order, treating non-extending records such as EV_NO_ACTION according to their format. Compare the reconstructed values to the signed digest, then appraise each important event against approved artifacts and configuration.',
        '从对应 Bank 规定的初值开始，按顺序重放属于该 PCR 的事件。按格式单独处理 EV_NO_ACTION 等不参与扩展的记录。先用重建的值核对签名保护的摘要，再逐条确认关键事件是否匹配获准的软件和配置。'),
        t('Matching replay binds the sequence of extended digests, not arbitrary log descriptions. For example, use the specified PE/COFF image hash rather than hashing a path string. Validate event semantics and measurement coverage; a matching but incomplete measurement design still leaves gaps.',
        '重放吻合能约束被扩展的摘要序列，不能自动认证所有日志描述。例如 EFI 程序要按规范计算 PE/COFF 镜像摘要，不能只哈希路径字符串。还要检查事件语义和覆盖范围；没被度量的输入不会凭空得到保护。'))
    chapter('pcr',t('PCR & event log','PCR 与事件日志'),t('What does a PCR remember?','一个 PCR 能记住什么？'),b,'pcr pcrextend eventlog riv')

    b=seq(t('A new challenge for every decision','每次判断都使用新挑战'),
        (dev,'←',srv,t('01  Send unpredictable nonce N and requested bank / indices. Retain the expected selection, policy and expiry.','01  发送不可预测的随机挑战 N 和要求的 Bank、编号。留存预期选择、策略和过期时间。')),
        (dev,'→',srv,t('02  TPM2_Quote signs a TPMS_ATTEST structure using the registered AK. Send the structure, signature, PCR values and corresponding event logs.','02  TPM2_Quote 用注册的 AK 签署 TPMS_ATTEST 结构。发回结构、签名、PCR 值和相应事件日志。')),
        (dev,'←',srv,t('03  Verify, consume the challenge and evaluate the reference policy. Return a scoped, short-lived decision to the relying party.','03  验证并消费挑战，评估参考策略。把限定用途、短期有效的结果交给依赖方。')))
    b+=code('TPMS_ATTEST\n├─ magic = 0xff544347   type = 0x8018 (QUOTE)\n├─ qualifiedSigner      extraData = N\n├─ clockInfo            firmwareVersion\n└─ attested.quote\n   ├─ pcrSelect = sha256:16\n   └─ pcrDigest = SHA256(PCR16)\n\nsignature = Sign_AK(marshal(TPMS_ATTEST))')
    b+=p(t('In this RSA/SHA-256 example the Quote covers the serialized structure, not the event log. For multiple selected values, concatenate the raw PCRs in the selection order, ascending by index within each bank, then hash using the Quote signing scheme’s hash. This hash need not be the bank algorithm. The selection itself is also signed.',
        '这个 RSA/SHA-256 示例中，签名覆盖序列化结构，不直接覆盖日志。若有多项，按选择列表的顺序取各 Bank 的值，Bank 内按编号升序拼接 PCR 原始字节，再用 Quote 签名方案指定的哈希算法计算摘要。该算法不一定与 Bank 相同。PCR 选择本身也在签名范围内。'))
    b+=flow(t('Four independent checks','四项相互独立的检查'),
        (t('Identity','身份'),t('Verify with the enrolled AK, expected type, signer profile and allowed algorithm.','使用注册 AK，核验结构类型、签名者要求和算法。')),
        (t('Freshness','新鲜度'),t('Match the current, unused nonce and session. Reject stale or duplicate results.','匹配本次未使用的随机挑战和会话，拒绝过期与重复结果。')),
        (t('Coverage','覆盖范围'),t('Require the exact selection and recompute pcrDigest. Replay relevant logs.','要求准确的 PCR 选择，重算摘要，重放相应日志。')),
        (t('Policy','策略'),t('Compare with approved versions, configuration and revocations. Fail closed if evidence is missing.','对照获准版本、配置和撤销项。缺少必要证据时不放行。')))
    b+=note(t('What about a relay?','如果请求被转发呢？'),t('A nonce prevents simple reuse but does not bind the network endpoint by itself. In a production protocol bind the challenge to the intended session, relying party and key receiving the result. TPM clock data is not a substitute for verifier-side freshness checks.',
        '随机挑战可以防止简单重放，却不能独自绑定网络端点。生产协议应把挑战绑定到预期会话、依赖方和接收结果的密钥。TPM 时钟信息不能替代验证方的新鲜度检查。'))
    b+=f'<a class="related" href="/trusted-boot-attestation-atlas/{t("index.html","index.zh.html")}">{t("Explore the RATS roles","延伸阅读：RATS 角色与远程证明")} ↗</a>'
    chapter('quote',t('Remote attestation','远程证明'),t('What does a Quote actually sign?','Quote 到底签了什么？'),b,'quote checkquote lib rats riv')

    b=flow(t('QEMU + swtpm · one software instance per VM','QEMU + swtpm · 每个虚拟机独立实例'),
        (t('Guest','客户机'),t('UEFI and the guest driver send TPM commands.','UEFI 和客户机驱动发送 TPM 命令。')),
        ('QEMU',t('A TIS or CRB frontend presents a TPM device.','TIS 或 CRB 前端呈现 TPM 设备。')),
        ('swtpm',t('A socket carries requests to a software TPM using libtpms.','经套接字交给基于 libtpms 的软件 TPM。')),
        (t('State','状态'),t('Separate state storage preserves seeds, NV and persistent objects.','独立状态存储保存种子、NV 和持久对象。')))
    b+=h(t('How libvirt describes it','libvirt 如何描述这个设备'))
    b+=code("""<devices>
  <tpm model="tpm-crb">
    <backend type="emulator" version="2.0"/>
  </tpm>
</devices>""")
    b+=p(t('This is a domain XML fragment for a compatible machine, not a complete VM. libvirt can manage the emulator lifecycle and its private state. The frontend defines the register interface seen by the guest; the backend determines who implements the commands. The standalone lab below connects directly to swtpm and does not start QEMU.',
        '这是适配机型的域 XML 片段，不是一台完整虚拟机。libvirt 可以管理模拟器生命周期及私有状态。前端决定客户机看到的寄存器接口，后端决定谁执行命令。下方独立实验直接连接 swtpm，并不启动 QEMU。'))
    b+=table([t('Implementation','实现'),t('Trust boundary','信任边界'),t('Review question','审查问题')],
        ('dTPM / fTPM',t('Discrete TPM hardware / firmware in a protected processor environment.','独立 TPM 硬件 / 处理器受保护环境里的固件实现。'),t('Which firmware, buses, isolation mechanisms and vendor roots are trusted?','依赖哪些固件、总线、隔离机制和厂商根？')),
        (t('Passthrough','物理直通'),t('Guest accesses a host TPM through a backend. Not a fresh private chip per VM.','客户机通过后端访问宿主 TPM，不会凭空获得独立芯片。'),t('Are exclusive ownership, boot measurements and migration restrictions understood?','独占、启动度量归属和迁移限制是否明确？')),
        ('swtpm',t('Software process and state under host management.','由宿主管理的软件进程和状态。'),t('Who can copy or restore state? Encryption at rest alone does not stop a privileged live host.','谁可以复制、恢复状态？仅静态加密不能抵御运行中的特权宿主。')),
        ('Azure Confidential VM',t('On supported deployments a hardware report binds the guest vTPM AK to a protected VM environment.','在受支持的部署上，硬件报告将客户机 vTPM 的 AK 绑定到受保护的虚拟机环境。'),t('Verify the report, TCB, measured environment and AK binding before relying on the guest Quote.','先核验硬件报告、TCB、受度量环境和 AK 绑定，再信任客户机 Quote。')))
    b+=note(t('Migration is an identity operation','迁移也在搬运身份'),t('Coordinate disk, memory and vTPM state. Authenticate the destination, protect transfer keys, prevent the source from resuming and track a generation outside rollbackable state. A clone should usually receive a new identity. Losing the vTPM can make a sealed disk key unavailable.',
        '磁盘、内存和 vTPM 状态要协调迁移。认证目标、保护传输密钥、阻止源实例再次运行，并在可回滚状态之外记录代际。克隆机通常应重新注册身份。丢失 vTPM 可能导致密封的磁盘密钥无法恢复。'))
    chapter('vtpm',t('Virtual TPM','虚拟 TPM'),t('Who controls a virtual TPM?','谁控制着虚拟 TPM？'),b,'qemu libvirt sw azure')

    b=p(t('On Linux, tpm2-tools uses a TCTI transport to reach a TPM. /dev/tpmrm0 is the kernel resource-manager device. It manages transient resources for clients. /dev/tpm0 is the raw interface. Check the transport before each experiment; an unset variable may cause automatic device selection.',
        'Linux 上 tpm2-tools 通过 TCTI 传输接口访问 TPM。/dev/tpmrm0 是内核资源管理器设备，帮助不同客户端管理瞬态资源；/dev/tpm0 是原始接口。每次实验前先确认目标，未设置传输接口时工具可能自动选择设备。'))
    b+=h(t('Read-only inventory on an authorized Linux system','在授权 Linux 系统上只读检查'))
    b+=code('ls -l /dev/tpm*\n(\n  export TPM2TOOLS_TCTI=device:/dev/tpmrm0\n  tpm2_getcap properties-fixed\n  tpm2_getcap pcrs\n  tpm2_getcap handles-persistent\n  tpm2_pcrread sha256:0,2,4,7\n)\ntpm2_eventlog /sys/kernel/security/tpm0/binary_bios_measurements')
    b+=p(t('The subshell limits the transport setting. Look for the manufacturer, firmware revision, enabled banks and persistent handles. Use only an allocated bank. The firmware log needs the relevant kernel support, mounted securityfs and read permission. A missing log does not mean PCRs are zero. Do not publish machine identifiers or raw event logs casually.',
        '子 Shell 将传输设置限定在括号内。查看厂商、固件版本、启用的 Bank 和持久句柄，只读取已分配的 Bank。固件日志依赖内核支持、securityfs 挂载及读取权限。没有日志不等于 PCR 全零。不要随意公开设备标识或完整事件日志。'))
    b+=table([t('Command pair','命令组合'),t('Input → output','输入 → 输出'),t('Pitfall','易错点')],
        ('createek / createak',t('Template and parent → public area, object reference, Name.','模板和父对象 → 公有区、对象引用、Name。'),t('Creating an EK does not produce a vendor certificate.','创建 EK 不会自动获得厂商证书。')),
        ('makecredential / activatecredential',t('EK public area, AK Name and S → blob → recovered S.','EK 公有区、AK Name、S → 凭据包 → 恢复 S。'),t('The registrar can run MakeCredential offline with -T none. Activation needs the target TPM and authorizations.','制证可用 -T none 离线完成；激活需要目标 TPM 和授权。')),
        ('quote / checkquote',t('AK, nonce and selection → message, signature and PCR file.','AK、挑战和选择 → 消息、签名与 PCR 文件。'),t('Supply the stored nonce and registered AK, not replacements supplied in the response. Check the exact selection separately.','使用验证方保存的挑战和已注册 AK，不接受响应中临时指定的替代值。另核对所选 PCR。')),
        ('pcrread / eventlog',t('Current values / firmware event sequence.','当前寄存器值 / 固件事件序列。'),t('A live register may change between reads. Capture a coherent snapshot and include later OS logs as needed.','两次读取间寄存器可能变化。需获取一致的快照，必要时补充 OS 后续日志。')))
    b+=note(t('Keep writes in the simulator','写操作留在模拟器里'),t('Do not clear a production TPM, evict persistent objects or extend real PCRs to follow a tutorial. The lab uses a fresh, network-isolated software TPM with no host device mapping.',
        '不要为了跟练清空生产 TPM、驱逐持久对象或扩展真实 PCR。实验使用全新的断网软件 TPM，不映射宿主设备。'))
    chapter('tools','tpm2-tools',t('Start with the right device','先确认工具连的是哪一个 TPM'),b,'pcrread eventlog createak quote checkquote')

    b=p(t('Run a real credential activation and signed Quote with a software TPM. Device and verifier are two logical roles in one disposable container. Files in wire/ stand in for messages. The verifier knows the lab EK at provisioning and computes an independent reference from the approved string boot:v1. No hardware certificate, remote network or production event log is involved.',
        '使用软件 TPM 真正执行凭据激活和 Quote 签名。设备与验证方是同一临时容器中的两个逻辑角色，wire/ 目录里的文件充当网络消息。验证方在配置时固定实验 EK，并从批准的字符串 boot:v1 独立计算预期值。这里不涉及硬件证书、真实远程网络或生产事件日志。'))
    b+=f"""<div class="downloads"><a download href="Dockerfile">↓ Dockerfile</a><a download href="quote-lab.sh">↓ quote-lab.sh</a></div>"""
    b+=h(t('1 · Build and run','1 · 构建与运行'))
    b+=p(t('Save both files under their original names in one folder. Read the script before running it. Build with Docker and network access to Debian, then run offline in Bash or a compatible shell. No sudo inside the container, no mounted host directories. The container disappears when the script ends.',
        '将两个文件按原名保存在同一目录，先阅读脚本。构建 Docker 镜像时需要访问 Debian 软件源，运行时断网。以下命令适合 Bash 等终端，容器内不使用 sudo，也不挂载宿主目录。执行结束后容器自动移除。'))
    b+=code('docker build -t tpm-atlas-local:bookworm - < Dockerfile\n'
        'docker run --rm -i --network none --read-only \\'+'\n'
        '  --tmpfs /tmp:rw,noexec,nosuid,size=32m --cap-drop ALL \\'+'\n'
        '  --security-opt=no-new-privileges tpm-atlas-local:bookworm < quote-lab.sh')
    b+=h(t('2 · Trace the evidence','2 · 沿着文件看证明过程'))
    b+=flow(t('One run, three directories','一次实验，三个目录'),
        ('device/',t('AK context and recovered enrollment secret.','AK 上下文和恢复的注册秘密。')),
        ('wire/',t('Challenge, public area and signed evidence.','挑战、公有区和签名证据。')),
        ('verifier/',t('Pinned EK, enrolled AK, nonce and local policy.','固定 EK、注册 AK、挑战及本地策略。')),
        (t('Verdict','结论'),t('Separate verification from policy evaluation.','先检查证据，再判断是否合规。')))
    script=(ROOT/'quote-lab.sh').read_text()
    b+=code(script[script.index('quote() {'):script.index('# Check signed')].strip())
    b+=p(t('The verifier checks a restricted RSA signing profile and recomputes the AK Name. It checks an HMAC made with the activation secret before storing the AK public area. For every new decision it generates 32 random challenge bytes. The Quote selection is exactly SHA-256 PCR 16, encoded as one bank with the three-byte bitmap 00 00 01.',
        '验证方检查受限 RSA 签名密钥属性并重算 AK Name。确认激活秘密生成的 HMAC 后，才保存 AK 公有区。每次新决策都生成 32 字节随机挑战。Quote 只选择 SHA-256 Bank 的 PCR 16，对应三个字节的位图 00 00 01。'))
    b+=code('approved = SHA256("boot:v1")\nPCR16 = SHA256(00 × 32 ‖ approved)\nexpected pcrDigest = SHA256(PCR16)')
    b+=h(t('3 · Predict the three outcomes','3 · 预测三次判定'))
    b+=table([t('Case','场景'),t('Cryptographic check','密码学检查'),t('Decision','最终判断')],
        ('boot:v1',t('Enrolled signer, fresh nonce, matching PCR file.','签名者已注册，挑战新鲜，PCR 文件一致。'),t('ACCEPT · matches the independent baseline.','通过 · 符合独立基线。')),
        (t('Replay','旧证据重放'),t('Original signature is intact but the verifier expects a different nonce.','原签名完好，但验证端已经换了随机挑战。'),t('REJECT · the old response still verifies against the previous nonce as a control.','拒绝 · 用旧挑战复核仍通过，确认区别在新鲜度。')),
        ('boot:v1 → extra',t('Fresh signature and PCR file are valid.','新签名有效，PCR 文件一致。'),t('REJECT · digest differs from the approved single-event state.','拒绝 · 摘要不再符合只允许一个事件的基线。')))
    b+=p(t('Compare these two signed digests to the PCR calculator above. The first is H(P₁), not P₁ itself. The second is H(P₂).','回到上方 PCR 计算器对照以下两个签名覆盖的摘要。第一个是 H(P₁)，不是 P₁ 本身；第二个是 H(P₂)。'))
    H=lambda data:sha256(data).digest()
    a=H(bytes(32)+H(b'boot:v1'))
    b+=code('H(P₁) = '+H(a).hex()+'\nH(P₂) = '+H(H(a+H(b'extra'))).hex())
    b+=f'<a class="related" href="#pcr">{t("Open PCR calculator","回到 PCR 计算器")} ↑</a>'
    b+='<details><summary>'+t('Read the complete lab script','展开完整实验脚本')+'</summary>'+code(script)+'</details>'
    b+=note(t('What a production service must add','走向真实部署还缺什么'),t('Separate the roles with authenticated transport, validate EK provenance and AK templates, persist one-use challenges with deadlines, appraise complete platform logs and apply a versioned reference policy. Replace the lab parser with a vetted TPM library. One synthetic PCR cannot establish the integrity of a real device.',
        '将两端部署到独立的信任边界，使用认证传输，核验 EK 来源与 AK 模板，保存有截止时间的一次性挑战，审查完整平台日志并使用版本化参考策略。用成熟 TPM 库替换实验专用解析器。单个合成 PCR 不足以证明真实设备的完整性。'))
    chapter('lab',t('Quote lab','远程证明实验'),t('One enrollment, three verdicts','一次注册，三次判定'),b,'sw activatecredential quote checkquote riv')
    nav=''.join(f'<a href="#{key}"><span>{n}</span>{short}</a>' for key,short,n,_ in chapters)
    home='../'+t('index.html','index.zh.html')
    title=t('TPM 2.0','TPM 2.0 技术')
    hero=[('01',t('Enroll','注册'),'EK / AK'),('02',t('Measure','度量'),'PCR / LOG'),('03',t('Attest','证明'),'NONCE / QUOTE'),('04',t('Verify','验证'),'POLICY')]
    nodes=''.join(f'<li><small>{n}</small><b>{v}</b><span>{d}</span></li>' for n,v,d in hero)
    return f"""<!doctype html>
<html lang="{t('en','zh-CN')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · ShundaZhang</title>
<link rel="icon" href="../favicon.svg">
<link rel="stylesheet" href="{asset('tpm.css')}">
<script src="../language.js"></script>
<script defer src="{asset('tpm.js')}"></script>
</head>
<body id="top">
<header><div class="wrap"><a href="{home}">← {t('Home','返回主页')}</a>
<div class="lang"><a data-atlas-lang="en" href="index.html" lang="en" aria-current="{t('page','false')}">EN</a><a data-atlas-lang="zh" href="index.zh.html" lang="zh-CN" aria-current="{t('false','page')}">中文</a></div></div></header>
<div class="hero"><div class="wrap">
<div><div class="kicker">20 / PLATFORM SECURITY</div>
<h1>{title}</h1>
<p>{t('How can a server tell what booted on a device? Follow an attestation key from enrollment to a signed Quote.', '服务器如何知道一台设备启动了什么？从注册一把证明密钥开始，读懂 PCR 度量与 Quote 签名。')}</p>
<a class="cta" href="#intro">{t('Start reading','开始阅读')} ↓</a><a href="#lab">{t('Run the lab','远程证明实验')} ↗</a></div>
<div class="circuit"><div class="chip" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3"><path d="M32 6 53 14V30Q53 47 32 58Q11 47 11 30V14Z"/><path d="M21 31l8 8 15-17"/></svg></div>
<ol>{nodes}</ol></div>
</div></div>
<div class="wrap layout"><nav aria-label="{t('Chapters','章节目录')}"><div class="kicker">{t('Reading index','阅读目录')}</div>{nav}</nav>
<main>{''.join(c[3] for c in chapters)}</main></div>
<footer class="wrap"><a href="{home}">← {t('Home','返回主页')}</a><a href="#top">{t('Back to top','回到顶部')} ↑</a></footer>
</body></html>
"""

if __name__=='__main__':
    for zh,name in enumerate(('index.html','index.zh.html')):
        (ROOT/name).write_text(render(zh),encoding='utf-8')
